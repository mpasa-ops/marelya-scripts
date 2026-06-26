import requests
from bs4 import BeautifulSoup
import json
import re
from urllib.parse import urlparse
import sys
from datetime import datetime

class MarelyaSEOAuditor:
    def __init__(self, target_url):
        self.url = target_url
        self.domain = urlparse(target_url).netloc
        self.issues = []
        self.score = 100
        
    def fetch_page(self, url):
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            resp = requests.get(url, headers=headers, timeout=15)
            return resp.text, resp.status_code
        except Exception as e:
            return None, str(e)
    
    def check_meta_tags(self, soup):
        title = soup.find('title')
        desc = soup.find('meta', attrs={'name': 'description'})
        
        if not title or len(title.text.strip()) < 10:
            self.issues.append({
                'type': 'CRITICAL',
                'category': 'Meta Title',
                'issue': f'Title zu kurz oder fehlend: "{title.text if title else "FEHLT"}"',
                'fix': 'Title sollte 50-60 Zeichen haben und Keywords enthalten'
            })
            self.score -= 15
            
        if not desc or len(desc.get('content', '')) < 50:
            self.issues.append({
                'type': 'HIGH',
                'category': 'Meta Description',
                'issue': 'Description fehlt oder zu kurz',
                'fix': 'Meta Description: 150-160 Zeichen, Call-to-Action, Keywords'
            })
            self.score -= 10
            
        og_title = soup.find('meta', property='og:title')
        if not og_title:
            self.issues.append({
                'type': 'MEDIUM',
                'category': 'Social Media',
                'issue': 'Open Graph Tags fehlen',
                'fix': 'Fuege og:title, og:description, og:image hinzu'
            })
            self.score -= 5
    
    def check_headings(self, soup):
        h1s = soup.find_all('h1')
        if len(h1s) == 0:
            self.issues.append({
                'type': 'CRITICAL',
                'category': 'Headings',
                'issue': 'Keine H1 Ueberschrift gefunden!',
                'fix': 'Jede Seite braucht genau EINE H1 mit Haupt-Keyword'
            })
            self.score -= 20
        elif len(h1s) > 1:
            self.issues.append({
                'type': 'HIGH',
                'category': 'Headings',
                'issue': f'{len(h1s)} H1 Tags gefunden (nur 1 erlaubt)',
                'fix': 'Reduziere auf eine H1, restliche als H2-H6'
            })
            self.score -= 10
            
        keywords = ['marketing', 'antalya', 'digital', 'agentur', 'seo', 'social media']
        headings_text = ' '.join([h.get_text() for h in soup.find_all(['h1','h2','h3'])])
        found_keywords = [k for k in keywords if k.lower() in headings_text.lower()]
        
        if len(found_keywords) < 2:
            self.issues.append({
                'type': 'MEDIUM',
                'category': 'Keywords',
                'issue': f'Nur {len(found_keywords)} Keywords in Headings gefunden',
                'fix': f'Nutze Keywords in H1/H2: {", ".join(keywords)}'
            })
            self.score -= 8
    
    def check_images(self, soup):
        images = soup.find_all('img')
        missing_alt = [img.get('src', 'unknown') for img in images if not img.get('alt')]
        
        if missing_alt:
            self.issues.append({
                'type': 'HIGH',
                'category': 'Bilder',
                'issue': f'{len(missing_alt)} Bilder ohne Alt-Text',
                'fix': 'Fuege beschreibende Alt-Texte mit Keywords hinzu',
                'examples': missing_alt[:3]
            })
            self.score -= min(len(missing_alt) * 2, 15)
    
    def check_performance_signals(self):
        try:
            import time
            start = time.time()
            html, status = self.fetch_page(self.url)
            load_time = time.time() - start
            
            if load_time > 3:
                self.issues.append({
                    'type': 'HIGH',
                    'category': 'Performance',
                    'issue': f'Seite laedt langsam: {load_time:.2f}s',
                    'fix': 'Bilder komprimieren, Caching aktivieren, CDN nutzen'
                })
                self.score -= 15
        except:
            pass
    
    def check_mobile_friendly(self, soup):
        viewport = soup.find('meta', attrs={'name': 'viewport'})
        if not viewport:
            self.issues.append({
                'type': 'CRITICAL',
                'category': 'Mobile',
                'issue': 'Kein Viewport Meta-Tag = nicht mobile-friendly',
                'fix': '<meta name="viewport" content="width=device-width, initial-scale=1">'
            })
            self.score -= 20
    
    def check_schema_markup(self, soup):
        scripts = soup.find_all('script', type='application/ld+json')
        if not scripts:
            self.issues.append({
                'type': 'MEDIUM',
                'category': 'Schema Markup',
                'issue': 'Keine Structured Data gefunden',
                'fix': 'Fuege LocalBusiness Schema mit Adresse, Oeffnungszeiten, Bewertungen hinzu'
            })
            self.score -= 10
    
    def check_internal_links(self, soup):
        links = soup.find_all('a', href=True)
        internal = [a for a in links if self.domain in a['href'] or a['href'].startswith('/')]
        
        if len(internal) < 3:
            self.issues.append({
                'type': 'MEDIUM',
                'category': 'Interne Links',
                'issue': f'Nur {len(internal)} interne Links gefunden',
                'fix': 'Verlinke mindestens 5-10 interne Seiten pro Seite'
            })
            self.score -= 8
    
    def generate_action_plan(self):
        critical = [i for i in self.issues if i['type'] == 'CRITICAL']
        high = [i for i in self.issues if i['type'] == 'HIGH']
        medium = [i for i in self.issues if i['type'] == 'MEDIUM']
        
        return {
            'sofort': critical,
            'diese_woche': high,
            'naechste_woche': medium
        }
    
    def run_full_audit(self):
        html, status = self.fetch_page(self.url)
        
        if not html:
            return {
                'error': f'Konnte Seite nicht laden: {status}',
                'url': self.url
            }
        
        soup = BeautifulSoup(html, 'html.parser')
        
        self.check_meta_tags(soup)
        self.check_headings(soup)
        self.check_images(soup)
        self.check_performance_signals()
        self.check_mobile_friendly(soup)
        self.check_schema_markup(soup)
        self.check_internal_links(soup)
        
        self.score = max(0, min(100, self.score))
        
        return {
            'url': self.url,
            'audit_date': datetime.now().isoformat(),
            'seo_score': self.score,
            'rating': 'Kritisch' if self.score < 50 else 'Verbesserung' if self.score < 75 else 'Gut',
            'total_issues': len(self.issues),
            'action_plan': self.generate_action_plan(),
            'all_issues': self.issues,
            'quick_wins': [i for i in self.issues if i['type'] == 'MEDIUM']
        }

if __name__ == '__main__':
    url = sys.argv[1] if len(sys.argv) > 1 else 'https://marelyaajans.com'
    auditor = MarelyaSEOAuditor(url)
    result = auditor.run_full_audit()
    print(json.dumps(result, indent=2, ensure_ascii=False))
