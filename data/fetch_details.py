import time
import random
from typing import Dict, List
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from bs4 import BeautifulSoup


def re_split(line: str) -> List[str]:
    seps = ['\n', '；', ';', '。', '、', ',', '\t']
    out = [line]
    for s in seps:
        parts = []
        for piece in out:
            parts.extend([p.strip() for p in piece.split(s) if p.strip()])
        out = parts
    return out


def _clean_line(s: str) -> str:
    import re
    s = re.sub(r'^\s*[\d一二三四五六七八九十]+[\).．、\s-]*', '', s)
    s = s.replace('\xa0', ' ').strip()
    s = re.sub(r'\s{2,}', ' ', s)
    s = s.strip(' -–—:：;；,.。')
    return s


def fetch_job_details(url: str) -> Dict:
    """Fetch and clean job detail page: returns dict with job_description, requirements, skills.
    Uses a visible (non-headless) Playwright browser to avoid rendering differences.
    """
    result = {'job_description': '', 'requirements': [], 'skills': []}
    if not url:
        return result

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, args=['--no-sandbox'])
            context = browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            page = context.new_page()
            page.goto(url, timeout=20000)
            time.sleep(random.uniform(2, 4))

            desc_selectors = [
                '.job-sec-text', '.job-detail-text', '.text-desc', '.job-description',
                "[class*='desc']", '.job-detail', '.detail-content', '.content-main', '.job-sec'
            ]

            for sel in desc_selectors:
                try:
                    page.wait_for_selector(sel, timeout=3000)
                    break
                except PlaywrightTimeout:
                    continue

            html = page.content()
            soup = BeautifulSoup(html, 'html.parser')

            for sel in desc_selectors:
                el = soup.select_one(sel)
                if el and el.get_text(strip=True):
                    result['job_description'] = el.get_text(separator='\n').strip()
                    break

            if not result['job_description']:
                keywords = ['任职要求', '职位要求', '任职资格', '岗位职责', '岗位要求', '要求', '职责', '技能']
                candidates = []
                for tag in soup.find_all(['p', 'div', 'li']):
                    txt = tag.get_text(separator=' ').strip()
                    if not txt:
                        continue
                    if any(k in txt for k in keywords):
                        candidates.append(txt)
                if candidates:
                    result['job_description'] = '\n'.join(candidates[:6])

            desc_text = result['job_description']
            reqs = []
            if desc_text:
                parts = []
                for line in desc_text.split('\n'):
                    for seg in [s.strip() for s in re_split(line)]:
                        if seg:
                            parts.append(seg)

                for ptxt in parts:
                    if len(ptxt) < 4:
                        continue
                    if any(k in ptxt for k in ['要求', '任职', '经验', '学历', '技能', '职责']):
                        cleaned = _clean_line(ptxt)
                        if cleaned and cleaned not in reqs:
                            reqs.append(cleaned)
                    else:
                        if any(tech.lower() in ptxt.lower() for tech in ['python','java','javascript','react','vue','docker','kubernetes','mysql','redis','aws']):
                            cleaned = _clean_line(ptxt)
                            if cleaned and cleaned not in reqs:
                                reqs.append(cleaned)

            result['requirements'] = reqs[:15]

            skill_keywords = [
                'Python', 'Java', 'JavaScript', 'React', 'Vue', 'Node.js', 'MySQL', 'Redis', 'MongoDB',
                'Docker', 'Kubernetes', 'AWS', 'Git', 'Linux', 'Spring', 'Django', 'Flask', 'FastAPI'
            ]
            found_skills = []
            for sk in skill_keywords:
                if sk.lower() in (result['job_description'] or '').lower():
                    found_skills.append(sk)
            result['skills'] = found_skills

            browser.close()
            return result

    except Exception as e:
        print(f"详情抓取失败(fetch_details): {e}")
        return result
