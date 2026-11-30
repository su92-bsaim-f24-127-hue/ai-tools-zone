"""Static editorial pages and freshness records; no browser or third-party build dependency."""
from urllib.parse import quote, urlparse
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from datetime import datetime, timezone, timedelta
import hashlib
import json
import re

ROOT = Path(__file__).parent
# Pakistan has a fixed UTC+05:00 offset. Keep local Windows and UTC CI dates aligned
# without requiring an OS timezone database on Windows.
SITE_TIMEZONE = timezone(timedelta(hours=5))

def content_date(now=None):
    return (now or datetime.now(timezone.utc)).astimezone(SITE_TIMEZONE).date()

CONTENT = json.loads((ROOT / 'data/seo-content.json').read_text(encoding='utf-8'))
BLOG = json.loads((ROOT / 'data/blog-content.json').read_text(encoding='utf-8'))
SETTINGS = json.loads((ROOT / 'data/site-settings.json').read_text(encoding='utf-8'))
CATALOG_FILE = ROOT / 'data/catalog.json'
CATALOG = json.loads(CATALOG_FILE.read_text(encoding='utf-8')) if CATALOG_FILE.is_file() else []
PRODUCTS_BY_PATH = {'/products/' + p['slug'] + '/': p['name'] for p in CATALOG if 'slug' in p and 'name' in p}
WHATSAPP_NUMBER = ''.join(ch for ch in str(SETTINGS.get('whatsappNumber','')) if ch.isdigit())
CATEGORIES = {c['name']: c for c in CONTENT['categories']}
GROWTH_GUIDES_FILE = ROOT / 'data/growth-guides.json'
GROWTH_GUIDES = json.loads(GROWTH_GUIDES_FILE.read_text(encoding='utf-8'))['guides'] if GROWTH_GUIDES_FILE.is_file() else []
HUBS = {
    'products': ('All AI Tools & Subscriptions in Pakistan', 'Explore all 32 AI tools and digital software subscriptions in Pakistan. Compare listed PKR plans, duration, and access types with WhatsApp ordering.'),
    'categories': ('Browse AI Tools & Software Categories', 'Browse AI tools and digital subscriptions in Pakistan by workflow category: AI assistants, video, voice, graphic design, development, and productivity.'),
    'use-cases': ('AI Tools by Use Case & Workflow', 'Find practical AI tools tailored for students, content creators, developers, and businesses in Pakistan. Compare PKR pricing and access requirements.'),
    'compare': ('Compare AI Tools & Subscriptions', 'Compare top AI tools side by side for Pakistani users. Evaluate feature differences, workflow fit, and transparent PKR pricing before purchasing.'),
    'alternatives': ('AI Tool Alternatives in Pakistan', 'Explore budget-friendly AI tool alternatives in Pakistan. Compare features, access types, and listed PKR prices to find the right software fit.'),
    'guides': ('AI Subscription Buying Guides Pakistan', 'Practical buying guides for AI tools in Pakistan. Learn how to verify account access types, compare PKR prices, and avoid common subscription risks.'),
    'pricing': ('AI Tool Prices in Pakistan (From PKR 450)', 'Compare all 32 AI subscription prices in Pakistan: ChatGPT Plus PKR 3,000/mo, plans from PKR 450. Pay via JazzCash, Easypaisa or bank — order on WhatsApp.'),
    'blog': ('AI Tools Guides & News in Pakistan', 'Read practical guides, tutorials, and price comparisons for AI tools in Pakistan. Expert advice on local payments, freelancing, and creative workflows.')
}
e = lambda value: escape(str(value if value is not None else ''), quote=True)

def is_safe_url(url: str) -> bool:
    if not url:
        return False
    if any(ord(c) <= 32 or ord(c) == 127 for c in url):
        return False
    if any(c in url for c in '<>"\'\\'):
        return False
    if url.startswith('//'):
        return False
    if url.startswith('/'):
        after_slash = url[1:].lstrip().lower()
        if any(after_slash.startswith(scheme) for scheme in ['javascript:', 'data:', 'vbscript:', 'file:', 'about:']):
            return False
        return True
    if url.startswith('https://'):
        try:
            parsed = urlparse(url)
            if parsed.scheme == 'https' and parsed.netloc and not parsed.netloc.startswith('.'):
                return True
        except Exception:
            return False
        return False
    return False

def render_text(value):
    if value is None:
        return ''
    text = str(value)
    def link_replacer(match):
        anchor_text = match.group(1)
        url = match.group(2).strip()
        if is_safe_url(url):
            safe_text = escape(anchor_text, quote=True)
            safe_href = escape(url, quote=True)
            return f'<a href="{safe_href}">{safe_text}</a>'
        return escape(match.group(0), quote=True)

    pattern = r'\[([^\]]+)\]\(([^)\s]+)\)'
    result = []
    last_idx = 0
    for m in re.finditer(pattern, text):
        start, end = m.span()
        result.append(escape(text[last_idx:start], quote=True))
        result.append(link_replacer(m))
        last_idx = end
    result.append(escape(text[last_idx:], quote=True))
    return ''.join(result)

def category_path(name):
    return '/categories/' + CATEGORIES[name]['slug'] + '/'

def product_path(product):
    return '/products/' + product['slug'] + '/'

def label_for(path):
    if not path:
        return ''
    normalized = '/' + path.strip('/') + '/' if path.strip('/') else '/'
    if path.strip('/') in HUBS:
        return HUBS[path.strip('/')][0]
    for category in CONTENT['categories']:
        if category_path(category['name']) in (path, normalized):
            return category['heading']
    for page in CONTENT['pages']:
        if page['path'] in (path, normalized):
            return page['title']
    for article in BLOG['articles']:
        if article['path'] in (path, normalized):
            return article['title']
    for guide in GROWTH_GUIDES:
        if guide['path'] in (path, normalized):
            return guide['title']
    if normalized in PRODUCTS_BY_PATH:
        return PRODUCTS_BY_PATH[normalized]
    if path in PRODUCTS_BY_PATH:
        return PRODUCTS_BY_PATH[path]
    return {'/terms/':'Ordering, refunds and warranty', '/about/':'About AI Tools Zone and contact', '/faq/':'Frequently Asked Questions (FAQs)'}.get(path, path)

def links(entries):
    items = []
    for item in entries:
        if isinstance(item, tuple):
            path, text = item
        else:
            path, text = item, label_for(item)
        items.append(f'<li><a href="{path}">{e(text)}</a></li>')
    return '<ul class="reading-links">' + ''.join(items) + '</ul>'

def breadcrumbs(items):
    return '<nav aria-label="Breadcrumb"><ol class="breadcrumb">' + ''.join(
        f'<li><a href="{e(url)}">{e(label)}</a></li><li aria-hidden="true">/</li>' if i < len(items)-1 else f'<li aria-current="page">{e(label)}</li>'
        for i, (label,url) in enumerate(items)) + '</ol></nav>'

def breadcrumb_schema(origin, items):
    return {'@type':'BreadcrumbList','@id':origin+items[-1][1]+'#breadcrumb','itemListElement':[{'@type':'ListItem','position':i+1,'name':label,'item':origin+url} for i,(label,url) in enumerate(items)]}

def faq_html(items):
    # Visible answers are useful even without a search-engine FAQ enhancement.
    return '<section class="content-block"><h2>Questions before you choose</h2>' + ''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q,a in items) + '</section>'

def price_markup(product):
    current=f'<span class="price-current">PKR {product["price"]:,}</span>'
    regular=product.get('regularPrice')
    if isinstance(regular,int) and regular>product['price']:
        percent=round((regular-product['price'])*100/regular)
        return current+f'<span class="price-discount"><del>PKR {regular:,}</del><b>{percent}% off</b></span>'
    return current

def plan_table(products, caption='Compare seller-listed plans'):
    if not products:
        return '<p>No offers currently match this budget. <a href="/products/">Explore all listed plans</a>.</p>'
    rows=[]
    for p in products:
        order_url=f'https://wa.me/{WHATSAPP_NUMBER}?text={quote(p["orderMessage"])}'
        rows.append(f'<tr><th scope="row"><a href="{product_path(p)}">{e(p["name"])}</a><span class="table-category">{e(p["category"])}</span></th><td>{price_markup(p)}</td><td>{e(p["duration"])}</td><td>{e(p["access"])}</td><td><a class="inline-link" data-product-id="{e(p["id"])}" href="{e(order_url)}" target="_blank" rel="noopener noreferrer">Order on WhatsApp</a></td></tr>')
    return f'<div class="table-scroll" tabindex="0" role="region" aria-label="{e(caption)}"><table class="plan-table"><caption>{e(caption)}</caption><thead><tr><th scope="col">Tool</th><th scope="col">Listed price</th><th scope="col">Duration / allowance</th><th scope="col">Access</th><th scope="col">Next step</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'

PLAN_WORDS = {'pro', 'plus', 'premium', 'essential', 'edu', 'starter', 'business', 'creator', 'unlimited', 'core', 'private', 'key', '4k'}

def strip_plan_words(name):
    words = re.findall(r'[a-zA-Z0-9\.\-]+', name)
    filtered = [w for w in words if w.lower() not in PLAN_WORDS]
    return ' '.join(filtered).strip().lower()

def match_catalog_product(item, products, by_id):
    prod_id = item.get('product')
    if prod_id and prod_id in by_id:
        return by_id[prod_id]
    name = item.get('name', '')
    by_full_name = {p['name'].lower(): p for p in products}
    if name.lower() in by_full_name:
        return by_full_name[name.lower()]
    by_stripped = {}
    for p in products:
        s = strip_plan_words(p['name'])
        if s:
            by_stripped[s] = p
    s_name = strip_plan_words(name)
    if s_name and s_name in by_stripped:
        return by_stripped[s_name]
    return None

def source_anchor_for_item(item):
    name = item['name']
    url = item['officialUrl']
    u = urlparse(url)
    p = u.path.strip('/').lower()
    if not p:
        return f"{name} website ↗"
    if 'pricing' in p or 'plans' in p:
        return f"{name} pricing ↗"
    if 'doc' in p or 'docs' in u.netloc.lower():
        return f"{name} documentation ↗"
    return f"{name} website ↗"

def comparison_table(entries, products, by_id):
    """Show source-backed evaluation routes without inventing equivalent plans."""
    rows=[]
    for item in entries:
        product = match_catalog_product(item, products, by_id)
        name=e(item['name'])
        source=f'<a href="{e(item["officialUrl"])}" target="_blank" rel="noopener noreferrer">{e(source_anchor_for_item(item))}</a>'
        listing=(f'<a href="{product_path(product)}">Listed: PKR {product["price"]:,} for {product["duration"]}</a>' if product
                 else '<span>Not listed at AI Tools Zone</span>')
        rows.append(f'<tr><th scope="row">{name}</th><td>{source}</td><td>{listing}</td><td>{e(item["test"])}</td></tr>')
    return '<section class="content-block"><h2>Compare by the work you need done</h2><p>Vendor plan details can change and may vary by country or account. This guide gives you a fair test to run; it does not claim hands-on testing or equal plan entitlements.</p><div class="table-scroll" tabindex="0" role="region" aria-label="Tool comparison and official references"><table class="plan-table"><caption>Original workflow comparison with official vendor references</caption><thead><tr><th scope="col">Tool</th><th scope="col">Source</th><th scope="col">AI Tools Zone catalogue</th><th scope="col">A useful side-by-side test</th></tr></thead><tbody>'+''.join(rows)+'</tbody></table></div></section>'

def tiles(entries):
    cards = []
    for item in entries:
        path, title, summary = item[0], item[1], item[2]
        tag = item[3] if len(item) > 3 else ''
        cta = item[4] if len(item) > 4 else 'Read guide →'
        tag_html = f'<p class="eyebrow">{e(tag)}</p>' if tag else ''
        cards.append(f'<article class="editorial-card guide-card">{tag_html}<h2><a href="{path}">{e(title)}</a></h2><p>{e(summary)}</p><a class="guide-cta" href="{path}">{e(cta)}</a></article>')
    return '<div class="editorial-grid guide-grid">' + ''.join(cards) + '</div>'

PRODUCT_GUIDES = {
    'chatgpt': [
        ('/blog/chatgpt-plus-price-in-pakistan/', 'ChatGPT Plus price in Pakistan'),
        ('/how-to-buy-chatgpt-plus-in-pakistan/', 'How to buy ChatGPT Plus in Pakistan: price, access & setup'),
        ('/blog/how-to-pay-for-chatgpt-plus-pakistan/', 'How to pay for ChatGPT Plus (declines & solutions)'),
        ('/compare/chatgpt-vs-gemini/', 'ChatGPT Plus vs Gemini Pro comparison'),
        ('/compare/chatgpt-vs-claude/', 'ChatGPT Plus vs Claude Pro comparison'),
        ('/blog/deepseek-vs-chatgpt-plus-pakistan/', 'DeepSeek vs ChatGPT Plus comparison'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'gemini': [
        ('/compare/chatgpt-vs-gemini/', 'ChatGPT Plus vs Gemini Pro comparison'),
        ('/blog/ai-tools-for-pakistani-students-research-thesis/', 'AI tools for thesis & research in Pakistan'),
        ('/use-cases/ai-tools-for-students/', 'AI tools guide for Pakistani students'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'claude': [
        ('/compare/chatgpt-vs-claude/', 'ChatGPT Plus vs Claude Pro comparison'),
        ('/blog/deepseek-vs-chatgpt-plus-pakistan/', 'DeepSeek vs ChatGPT Plus comparison'),
        ('/use-cases/ai-tools-for-developers/', 'AI coding assistants for developers in Pakistan'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'cursor': [
        ('/blog/cursor-ai-pro-price-pakistan/', 'Cursor AI Pro price in Pakistan'),
        ('/blog/cursor-vs-copilot-pakistan/', 'Cursor AI vs GitHub Copilot in Pakistan'),
        ('/compare/replit-vs-lovable/', 'Replit Core vs Lovable Pro AI app builder'),
        ('/use-cases/ai-tools-for-developers/', 'AI coding assistants for developers in Pakistan'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'copilot': [
        ('/blog/github-copilot-price-in-pakistan/', 'GitHub Copilot price in Pakistan'),
        ('/blog/cursor-vs-copilot-pakistan/', 'Cursor AI vs GitHub Copilot in Pakistan'),
        ('/use-cases/ai-tools-for-developers/', 'AI coding assistants for developers in Pakistan'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'deepseek': [
        ('/blog/deepseek-vs-chatgpt-plus-pakistan/', 'DeepSeek vs ChatGPT Plus comparison'),
        ('/use-cases/ai-tools-for-developers/', 'AI coding assistants for developers in Pakistan'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'perplexity': [
        ('/blog/ai-tools-for-pakistani-students-research-thesis/', 'AI tools for thesis & research in Pakistan'),
        ('/use-cases/ai-tools-for-students/', 'AI tools guide for Pakistani students'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'canva': [
        ('/blog/canva-pro-price-in-pakistan/', 'Canva Pro price in Pakistan'),
        ('/compare/canva-vs-adobe/', 'Canva Pro Edu vs Adobe Creative Cloud comparison'),
        ('/blog/canva-pro-vs-adobe-creative-cloud-pakistan-freelancers/', 'Canva Pro vs Adobe CC for Pakistani freelancers'),
        ('/blog/ai-tools-for-pakistani-freelancers/', 'AI tools guide for Pakistani freelancers'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'adobe': [
        ('/compare/canva-vs-adobe/', 'Canva Pro Edu vs Adobe Creative Cloud comparison'),
        ('/blog/canva-pro-vs-adobe-creative-cloud-pakistan-freelancers/', 'Canva Pro vs Adobe CC for Pakistani freelancers'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'capcut': [
        ('/ai-video-editing-tools-pakistan/', 'Best AI video editing tools in Pakistan (CapCut, Descript & Runway)'),
        ('/compare/capcut-vs-runway/', 'CapCut Pro vs Runway Gen-4.5 comparison'),
        ('/blog/best-ai-video-generators-pakistan/', 'Best AI video generators in Pakistan (2026)'),
        ('/blog/faceless-youtube-automation-ai-tools-pakistan/', 'Faceless YouTube channel automation with AI'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'descript': [
        ('/blog/descript-price-in-pakistan/', 'Descript price in Pakistan'),
        ('/ai-video-editing-tools-pakistan/', 'Best AI video editing tools in Pakistan (CapCut, Descript & Runway)'),
        ('/blog/faceless-youtube-automation-ai-tools-pakistan/', 'Faceless YouTube channel automation with AI'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'runway': [
        ('/blog/runway-ai-subscription-pakistan/', 'Runway AI subscription in Pakistan — price & how to buy'),
        ('/compare/capcut-vs-runway/', 'CapCut Pro vs Runway Gen-4.5 comparison'),
        ('/blog/best-ai-video-generators-pakistan/', 'Best AI video generators in Pakistan (2026)'),
        ('/use-cases/ai-tools-for-creators/', 'AI tools for creators & video editors in Pakistan'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'veo': [
        ('/compare/capcut-vs-runway/', 'CapCut Pro vs Runway Gen-4.5 comparison'),
        ('/blog/best-ai-video-generators-pakistan/', 'Best AI video generators in Pakistan (2026)'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'leonardo': [
        ('/ai-image-generator-subscriptions-pakistan/', 'Best AI image generator subscriptions in Pakistan (Canva, Leonardo & Midjourney)'),
        ('/compare/leonardo-vs-midjourney/', 'Leonardo AI vs Midjourney comparison'),
        ('/blog/best-ai-image-generators-pakistan/', 'Best AI image generators in Pakistan (2026)'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'elevenlabs': [
        ('/blog/elevenlabs-price-in-pakistan/', 'ElevenLabs price in Pakistan'),
        ('/compare/elevenlabs-vs-playht/', 'ElevenLabs vs PlayHT comparison'),
        ('/blog/faceless-youtube-automation-ai-tools-pakistan/', 'Faceless YouTube channel automation with AI'),
        ('/use-cases/ai-tools-for-creators/', 'AI tools for creators & voiceover workflows'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'replit': [
        ('/compare/replit-vs-lovable/', 'Replit Core vs Lovable Pro comparison'),
        ('/blog/cursor-vs-copilot-pakistan/', 'Cursor AI vs GitHub Copilot in Pakistan'),
        ('/use-cases/ai-tools-for-developers/', 'AI coding assistants for developers in Pakistan'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'lovable': [
        ('/compare/lovable-vs-bolt-new-pakistan/', 'Lovable Pro vs Bolt.new Pro comparison'),
        ('/compare/replit-vs-lovable/', 'Replit Core vs Lovable Pro comparison'),
        ('/use-cases/ai-tools-for-developers/', 'AI coding assistants for developers in Pakistan'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'n8n': [
        ('/blog/ai-agency-automation-pakistan-n8n-make/', 'AI agency automation with n8n & Make in Pakistan'),
        ('/blog/ai-phone-agents-whatsapp-bots-pakistan/', 'AI phone agents & WhatsApp bots for Pakistani businesses'),
        ('/use-cases/ai-tools-for-business/', 'AI tools for business teams & automation'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'quillbot': [
        ('/blog/quillbot-premium-price-in-pakistan/', 'QuillBot Premium price in Pakistan'),
        ('/blog/ai-tools-for-pakistani-students-research-thesis/', 'AI tools for student thesis writing & Turnitin safety'),
        ('/blog/best-ai-tools-for-students-pakistan/', 'Best AI tools for Pakistani students (Free & Paid)'),
        ('/blog/cheap-ai-tools-for-students-pakistan/', '10 Best cheap AI tools for students in Pakistan'),
        ('/use-cases/ai-tools-for-students/', 'AI tools guide for Pakistani students'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'grammarly': [
        ('/blog/grammarly-premium-price-in-pakistan/', 'Grammarly Premium price in Pakistan'),
        ('/blog/ai-tools-for-pakistani-students-research-thesis/', 'AI tools for student thesis writing & Turnitin safety'),
        ('/blog/ai-tools-for-pakistani-freelancers/', 'Top AI tools for Pakistani freelancers on Upwork & Fiverr'),
        ('/use-cases/ai-tools-for-students/', 'AI tools guide for Pakistani students'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'nordvpn': [
        ('/guides/private-vs-shared-access/', 'Private vs shared account access: security & limits'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ],
    'surfshark': [
        ('/guides/private-vs-shared-access/', 'Private vs shared account access: security & limits'),
        ('/pricing/', 'Compare AI subscription prices in PKR')
    ]
}

def product_context(p):
    related = [page['path'] for page in CONTENT['pages'] if p['id'] in page['products']]
    note = ''
    if p['id'] == 'chatgpt':
        note = ('<section class="content-block"><h2>Confirm account ownership before ordering</h2>'
                '<p>OpenAI says an account is meant for the individual who created it. This listing is marked Private by the seller, but that label alone does not verify who created or controls an account. Ask the seller to explain the setup and confirm the current terms before paying; never share your password or one-time codes.</p>'
                '<p><a href="https://help.openai.com/en/articles/10471989-openai-account-sharing-policy" target="_blank" rel="noopener noreferrer">Read OpenAI account-sharing guidance</a>.</p></section>')
    elif p['id'] == 'canva':
        note = ('<section class="content-block"><h2>Check the Canva Education eligibility</h2>'
                '<p>This seller-listed Pro Edu invitation is not proof of a Canva Education entitlement. Canva Education is free for eligible K–12 teachers and schools; higher-education institutions are not currently eligible for that program. Check the current eligibility rules and ask the seller who controls the workspace and what happens if access is declined.</p>'
                '<p><a href="https://www.canva.com/education/eligibility-guidelines/" target="_blank" rel="noopener noreferrer">Check Canva Education eligibility</a>.</p></section>')
    guides = PRODUCT_GUIDES.get(p['id'], [])
    guides_html = ''
    if guides:
        guides_html = '<section class="content-block"><h2>Helpful guides & tutorials</h2>' + links(guides) + '</section>'
    return note + guides_html + '<section class="content-block"><h2>Choose this plan with context</h2>' + links([category_path(p['category'])] + related[:3] + ['/guides/private-vs-shared-access/']) + '</section>'

def _discovery_group(heading, entries):
    first, rest = entries[:5], entries[5:]
    html = f'<div class="discovery-group"><h3>{e(heading)}</h3>' + links(first)
    if rest:
        html += '<details class="discovery-more"><summary>Show more</summary>' + links(rest) + '</details>'
    return html + '</div>'

def home_discovery():
    return ('<section class="answer-strip wrap" aria-labelledby="buying-guides">'
            '<h2 id="buying-guides">Choose with a clearer picture: explore hubs, use cases, and guides.</h2>'
            '<p>Compare complete subscription plans, evaluate workflow options for your career or business, and compare access types and delivery terms before you buy.</p>'
            '<div class="discovery-groups">'
            + _discovery_group('Buying guides', [
                ('/buy-ai-tools-in-pakistan/', 'Buy AI Tools in Pakistan: Master Buying Guide & PKR Pricing'),
                ('/how-to-buy-chatgpt-plus-in-pakistan/', 'How to Buy ChatGPT Plus in Pakistan: Price, Access & Setup'),
                ('/best-ai-tools-for-students-pakistan/', 'Best Affordable AI Tools for Students in Pakistan'),
                ('/guides/choose-ai-subscription/', 'How to choose an AI subscription in Pakistan'),
                ('/guides/private-vs-shared-access/', 'Private vs shared account access: security & limits'),
                ('/blog/where-to-buy-ai-tools-pakistan/', 'Where to buy AI tools safely in Pakistan'),
                ('/guides/', 'AI subscription buying guides & review directory'),
            ])
            + _discovery_group('Use cases', [
                ('/use-cases/ai-tools-for-students/', 'Best AI tools for Pakistani students & thesis research'),
                ('/use-cases/ai-tools-for-creators/', 'AI tools for creators, freelancers & YouTube video editors'),
                ('/use-cases/ai-tools-for-developers/', 'AI coding assistants & app builders for developers'),
                ('/use-cases/ai-tools-for-business/', 'AI tools for business teams & agency automation'),
                ('/blog/free-ai-tools-pakistan/', 'Best free AI tools: practical starting guide'),
                ('/blog/ai-tools-for-pakistani-freelancers/', 'Top AI tools for Pakistani freelancers on Upwork & Fiverr'),
            ])
            + _discovery_group('Comparisons', [
                ('/products/', 'All 32 AI tools & digital subscriptions'),
                ('/pricing/', 'Compare AI tool subscription prices in PKR'),
                ('/categories/', 'Browse AI tools across 10 workflow categories'),
                ('/alternatives/', 'Cost-effective alternatives to popular AI tools'),
                ('/compare/chatgpt-vs-gemini/', 'ChatGPT Plus vs Gemini Pro (reasoning & context limits)'),
                ('/compare/chatgpt-vs-claude/', 'ChatGPT Plus vs Claude Pro (coding & technical writing)'),
                ('/compare/canva-vs-adobe/', 'Canva Pro vs Adobe Creative Cloud (design workflow & ROI)'),
                ('/compare/capcut-vs-runway/', 'CapCut Pro vs Runway Gen-4.5 (timeline editing vs generative video)'),
                ('/compare/leonardo-vs-midjourney/', 'Leonardo AI vs Midjourney (image generation & token plans)'),
                ('/compare/replit-vs-lovable/', 'Replit Core vs Lovable Pro (cloud IDE vs full-stack AI builder)'),
            ])
            + _discovery_group('Articles', [
                ('/ai-video-editing-tools-pakistan/', 'Best AI Video Editing Tools (CapCut, Descript & Runway)'),
                ('/ai-image-generator-subscriptions-pakistan/', 'Best AI Image Generator Subscriptions (Canva, Leonardo & Midjourney)'),
                ('/blog/deepseek-vs-chatgpt-plus-pakistan/', 'DeepSeek vs ChatGPT Plus (coding benchmarks & PKR cost)'),
                ('/blog/how-to-pay-for-chatgpt-plus-pakistan/', 'How to pay for ChatGPT Plus (declines & solutions)'),
                ('/blog/cheap-ai-subscriptions-pakistan/', 'Cheap AI subscriptions under PKR 1,000'),
                ('/blog/ai-tools-for-pakistani-students-research-thesis/', 'AI tools for student thesis writing & Turnitin safety'),
            ])
            + '</div></section>')

def build_pages(products, origin, shell, write):
    paths = []
    by_id = {p['id']:p for p in products}
    disclaimer = '<p class="offer-note">Prices describe AI Tools Zone offers, not vendor list prices. Availability, included features, eligibility and the final price are confirmed before payment. No official affiliation or endorsement is claimed. <a href="/guides/choose-ai-subscription/">See the buying checklist</a> and <a href="/guides/catalog-methodology/">how we compare offers</a>.</p>'

    def publish(path, title, description, content, listed=(), crumbs=None, extra_schema=(), seo_title=None, seo_description=None):
        items = crumbs or [('Home','/'), (title,path)]
        graph = [breadcrumb_schema(origin,items)]
        if listed:
            graph.append({'@type':'ItemList','@id':origin+path+'#plans','name':title,'itemListElement':[{'@type':'ListItem','position':i+1,'name':p['name'],'url':origin+product_path(p)} for i,p in enumerate(listed)]})
        graph.extend(extra_schema)
        h1_tag = '' if path == '/guides/' else f'<h1>{e(title)}</h1>'
        body = '<main id="main" class="wrap editorial-page">' + breadcrumbs(items) + h1_tag + content + '</main>'
        # SERP-only display fields: seo_title/seo_description change only what
        # search results and social shares show (<title>, meta description and
        # the OG/Twitter/WebPage values shell() derives from them). H1,
        # breadcrumbs and schema headlines keep using title/description.
        # seo_title values in the data are used directly for concise SERP titles;
        # only append default brand suffix when seo_title is missing.
        display_title = seo_title if seo_title else (title + ' | AI Tools Zone')
        display_description = seo_description if seo_description else description
        write(path.strip('/')+'/index.html',shell(display_title, display_description, path, body, {'@context':'https://schema.org','@graph':graph}, '/'))
        paths.append(path)

    for c in CONTENT['categories']:
        selected = [p for p in products if p['category']==c['name']]
        if not selected:
            raise ValueError('Empty category: '+c['name'])
        c_slug = c['slug']
        c_name = c['name']
        cat_logo = f'<div class="category-header-badge"><span class="category-icon"><img src="/assets/categories/{c_slug}.svg" alt="{e(c_name)} category logo" width="40" height="40" loading="lazy"></span></div>'
        intro = ''.join('<p>'+render_text(text)+'</p>' for text in c['intro'])
        content = cat_logo + intro + '<section class="content-block"><h2>Available listings and PKR prices</h2>' + plan_table(selected) + disclaimer + '</section>'
        content += '<section class="content-block"><h2>How to choose for your work</h2><p>'+render_text(c['choose'])+'</p></section>'
        content += faq_html(c['faq']) + '<section class="content-block"><h2>Related decisions</h2>'+links(c['related'])+'</section>'
        content += '<section class="content-block"><h2>Check the product source</h2><p>For current vendor features and terms, consult the official websites. Marketplace access conditions still need separate confirmation.</p><ul>'+''.join(f'<li><a href="{e(p["vendor"])}" target="_blank" rel="noopener noreferrer">{e(p["name"])} website</a></li>' for p in selected)+'</ul></section>'
        publish(category_path(c['name']),c.get('title') or c['heading'],c.get('description') or f'Compare {c["name"].lower()} listings in Pakistan by PKR price, duration and access. Read practical selection advice and confirm the specific offer before ordering.',content,selected,[('Home','/'),('Categories','/categories/'),(c['name'],category_path(c['name']))],seo_title=c.get('meta_title'),seo_description=c.get('meta_description'))

    for page in CONTENT['pages']:
        if page['path'] == '/alternatives/chatgpt/':
            ai_assistants = [p for p in products if p['category'] == 'AI Assistants']
            n_assistants = len(ai_assistants)
            names_str = ', '.join(p['name'] for p in ai_assistants)
            page['answer'] = f"AI Tools Zone lists {n_assistants} AI assistants: {names_str}. For a finished video, design or coding workflow, a task-specific tool may fit better than another general assistant."
            other_assistants = [p for p in ai_assistants if p['id'] != 'chatgpt']
            task_specific = [by_id[tid] for tid in ['capcut', 'canva', 'replit'] if tid in by_id]
            selected = other_assistants + task_specific

            content = '<p class="direct-answer">' + e(page['answer']) + '</p>'
            content += '<section class="content-block"><h2>Listed plans at a glance</h2>' + plan_table(other_assistants) + disclaimer + '</section>'
            content += '<section class="content-block"><h2>Task-specific tools</h2>' + plan_table(task_specific) + disclaimer + '</section>'
            if page.get('comparison'):
                content += comparison_table(page['comparison'], products, by_id)
            for heading, body in page['sections']:
                content += f'<section class="content-block"><h2>{e(heading)}</h2><p>{render_text(body)}</p></section>'
            content += faq_html(page['faq']) + '<section class="content-block"><h2>Continue your comparison</h2>' + links(page['related']) + '</section>'
            if page.get('sources'):
                content += '<section class="content-block"><h2>Official product references</h2><ul>' + ''.join(f'<li><a href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(name)}</a></li>' for name, url in page['sources']) + '</ul><p>These references describe the vendors. They do not establish authorization or the entitlements of an independently supplied offer.</p></section>'
            publish(page['path'], page['title'], page['description'], content, selected, [('Home', '/'), (HUBS[page['type']][0], '/' + page['type'] + '/'), (page['title'], page['path'])])
            continue

        selected=[by_id[id] for id in page['products'] if id in by_id]
        content='<p class="direct-answer">'+e(page['answer'])+'</p>'
        if selected:
            content += '<section class="content-block"><h2>Listed plans at a glance</h2>'+plan_table(selected)+disclaimer+'</section>'
        if page.get('comparison'):
            content += comparison_table(page['comparison'], products, by_id)
        for heading,body in page['sections']:
            content += f'<section class="content-block"><h2>{e(heading)}</h2><p>{render_text(body)}</p></section>'
        content += faq_html(page['faq']) + '<section class="content-block"><h2>Continue your comparison</h2>'+links(page['related'])+'</section>'
        if page.get('sources'):
            content += '<section class="content-block"><h2>Official product references</h2><ul>'+''.join(f'<li><a href="{e(url)}" target="_blank" rel="noopener noreferrer">{e(name)}</a></li>' for name,url in page['sources'])+'</ul><p>These references describe the vendors. They do not establish authorization or the entitlements of an independently supplied offer.</p></section>'
        publish(page['path'],page['title'],page['description'],content,selected,[('Home','/'),(HUBS[page['type']][0],'/'+page['type']+'/'),(page['title'],page['path'])],seo_title=page.get('meta_title'),seo_description=page.get('meta_description'))

    for article in BLOG['articles']:
        path=article['path']
        content='<p class="direct-answer">'+e(article['summary'])+'</p>'
        separator = chr(183)
        date_line = 'Published <time datetime="'+e(article['datePublished'])+'">'+e(article['dateLabel'])+'</time>'
        if article.get('dateModified'):
            date_line += ' '+separator+' Updated <time datetime="'+e(article['dateModified'])+'">'+e(article.get('dateModifiedLabel', article['dateModified']))+'</time>'
        content += '<p class="article-date">'+date_line+' '+separator+' Research and planning guide</p>'
        for section in article['sections']:
            content += '<section class="content-block"><h2>'+e(section['heading'])+'</h2>'
            content += ''.join('<p>'+render_text(paragraph)+'</p>' for paragraph in section.get('paragraphs',[]))
            for sub in section.get('subsections',[]):
                content += '<h3>'+e(sub['heading'])+'</h3>'
                content += ''.join('<p>'+render_text(paragraph)+'</p>' for paragraph in sub.get('paragraphs',[]))
                if sub.get('bullets'):
                    content += '<ul>'+''.join('<li>'+render_text(item)+'</li>' for item in sub['bullets'])+'</ul>'
            if section.get('table'):
                t = section['table']
                caption = t.get('caption', section['heading'])
                headers = t.get('headers', [])
                rows = t.get('rows', [])
                thead = ''.join(f'<th scope="col">{e(h)}</th>' for h in headers)
                tbody_rows = []
                for row in rows:
                    cells = ''.join(f'<td>{render_text(c)}</td>' if idx > 0 else f'<th scope="row">{render_text(c)}</th>' for idx, c in enumerate(row))
                    tbody_rows.append(f'<tr>{cells}</tr>')
                content += f'<div class="table-scroll" tabindex="0" role="region" aria-label="{e(caption)}"><table class="plan-table"><caption>{e(caption)}</caption><thead><tr>{thead}</tr></thead><tbody>{"".join(tbody_rows)}</tbody></table></div>'
            if section.get('bullets'):
                content += '<ul>'+''.join('<li>'+render_text(item)+'</li>' for item in section['bullets'])+'</ul>'
            content += '</section>'
        content += '<section class="content-block"><h2>Official references</h2><ul>'+''.join('<li><a href="'+e(ref['url'])+'" target="_blank" rel="noopener noreferrer">'+e(ref['name'])+'</a></li>' for ref in article['references'])+'</ul><p>Provider documentation describes its own product and policies; verify current availability and requirements before choosing a service.</p></section>'
        content += faq_html(article['faq'])
        prod_links = [r for r in article.get('related', []) if r.startswith('/products/')]
        if prod_links:
            primary_product = prod_links[0]
            prod_name = label_for(primary_product)
            content += (
                f'<section class="content-block">'
                f'<h2>Need AI tools in Pakistan without bank card declines?</h2>'
                f'<p>Avoid international transaction blocks and exchange rate markups. AI Tools Zone provides private accounts and subscriptions with local wallet settlement via JazzCash, Easypaisa, SadaPay, NayaPay, Raast or Pakistani bank transfer. Delivery time is shown on each plan.</p>'
                f'<p><a class="button button-lime" href="{primary_product}">View {e(prod_name)} plan &amp; PKR price →</a> '
                f'<a class="button button-outline" href="https://wa.me/{WHATSAPP_NUMBER}?text=Assalam-o-Alaikum%20AI%20Tools%20Zone%2C%20I%20am%20inquiring%20about%20a%20subscription%20after%20reading%20your%20guide." target="_blank" rel="noopener noreferrer">Order via WhatsApp ↗</a></p>'
                f'</section>'
            )
        content += '<section class="content-block"><h2>Explore related AI Tools Zone pages</h2>'+links(article['related'])+'</section>'
        article_schema={
            '@type':'Article','@id':origin+path+'#article','headline':article['title'],
            'description':article['description'],'datePublished':article['datePublished'],
            'inLanguage':'en-PK','mainEntityOfPage':origin+path,
            'author':{'@id':origin+'/#organization'},'publisher':{'@id':origin+'/#organization'}
        }
        if article.get('dateModified'):
            article_schema['dateModified'] = article['dateModified']
        extra = [article_schema]
        if article.get('include_faq_schema') and article.get('faq'):
            extra.append({
                '@type': 'FAQPage',
                '@id': origin + path + '#faq',
                'mainEntity': [{
                    '@type': 'Question',
                    'name': q,
                    'acceptedAnswer': {'@type': 'Answer', 'text': a}
                } for q, a in article['faq']]
            })
        publish(path,article['title'],article['description'],content,(),
                [('Home','/'),('Blog','/blog/'),(article['title'],path)],tuple(extra),
                seo_title=article.get('meta_title'),seo_description=article.get('meta_description'))

    for guide in GROWTH_GUIDES:
        path = guide['path']
        selected = [by_id[id] for id in guide.get('products', []) if id in by_id]
        content = '<p class="direct-answer">' + e(guide['summary']) + '</p>'
        separator = chr(183)
        date_line = 'Published <time datetime="' + e(guide['datePublished']) + '">' + e(datetime.strptime(guide['datePublished'], '%Y-%m-%d').strftime('%B %d, %Y')) + '</time>'
        if guide.get('dateModified'):
            date_line += ' ' + separator + ' Updated <time datetime="' + e(guide['dateModified']) + '">' + e(datetime.strptime(guide['dateModified'], '%Y-%m-%d').strftime('%B %d, %Y')) + '</time>'
        content += '<p class="article-date">' + date_line + ' ' + separator + ' Buyer Guide</p>'
        if selected:
            content += '<section class="content-block"><h2>Featured plans &amp; PKR prices</h2>' + plan_table(selected, 'Pakistani plans &amp; pricing') + disclaimer + '</section>'
        for section in guide['sections']:
            content += '<section class="content-block"><h2>' + e(section['heading']) + '</h2>'
            content += ''.join('<p>' + render_text(paragraph) + '</p>' for paragraph in section.get('paragraphs', []))
            if section.get('table'):
                t = section['table']
                caption = t.get('caption', section['heading'])
                headers = t.get('headers', [])
                rows = t.get('rows', [])
                thead = ''.join(f'<th scope="col">{e(h)}</th>' for h in headers)
                tbody_rows = []
                for row in rows:
                    cells = ''.join(f'<td>{render_text(c)}</td>' if idx > 0 else f'<th scope="row">{render_text(c)}</th>' for idx, c in enumerate(row))
                    tbody_rows.append(f'<tr>{cells}</tr>')
                content += f'<div class="table-scroll" tabindex="0" role="region" aria-label="{e(caption)}"><table class="plan-table"><caption>{e(caption)}</caption><thead><tr>{thead}</tr></thead><tbody>{"".join(tbody_rows)}</tbody></table></div>'
            if section.get('bullets'):
                content += '<ul>' + ''.join('<li>' + render_text(item) + '</li>' for item in section['bullets']) + '</ul>'
            content += '</section>'
        if guide.get('references'):
            content += '<section class="content-block"><h2>Official product sources &amp; vendor links</h2><ul>' + ''.join('<li><a href="' + e(ref['url']) + '" target="_blank" rel="noopener noreferrer">' + e(ref['name']) + ' ↗</a></li>' for ref in guide['references']) + '</ul><p>Official vendor websites govern global terms, direct USD pricing, and native capabilities. AI Tools Zone provides independent domestic procurement and PKR settlement in Pakistan.</p></section>'
        if guide.get('faq'):
            content += faq_html(guide['faq'])
        content += (
            f'<section class="content-block">'
            f'<h2>Ready to order AI tools in Pakistan?</h2>'
            f'<p>Avoid international bank card declines and foreign currency exchange markups. AI Tools Zone provides subscriptions with local payment via JazzCash, Easypaisa, or bank transfer. Delivery time is shown on each plan.</p>'
            f'<p><a class="button button-lime" href="/products/">Browse all 32 tools &amp; PKR prices →</a> '
            f'<a class="button button-outline" href="https://wa.me/{WHATSAPP_NUMBER}?text=Assalam-o-Alaikum%20AI%20Tools%20Zone%2C%20I%20would%20like%20to%20inquire%20about%20a%20subscription%20after%20reading%20your%20buying%20guide." target="_blank" rel="noopener noreferrer">Order via WhatsApp ↗</a></p>'
            f'</section>'
        )
        if guide.get('related'):
            content += '<section class="content-block"><h2>Explore related AI tools &amp; guides</h2>' + links(guide['related']) + '</section>'
        article_schema = {
            '@type': 'Article',
            '@id': origin + path + '#article',
            'headline': guide['title'],
            'description': guide['description'],
            'datePublished': guide['datePublished'],
            'dateModified': guide.get('dateModified', guide['datePublished']),
            'inLanguage': 'en-PK',
            'mainEntityOfPage': origin + path,
            'author': {'@id': origin + '/#organization'},
            'publisher': {'@id': origin + '/#organization'}
        }
        publish(path, guide['title'], guide['description'], content, selected,
                [('Home', '/'), (guide['title'], path)], (article_schema,),
                seo_title=guide.get('meta_title'),seo_description=guide.get('meta_description'))

    for hub,(title,intro) in HUBS.items():
        content='<p class="direct-answer">'+e(intro)+'</p>'
        selected=[]
        if hub == 'products':
            selected=products
            content += '<p class="lead-text">Browse our catalog of AI accounts and digital tools in Pakistan. Compare seller-listed PKR prices, subscription durations, and access types before ordering on WhatsApp. For budget breakdowns, <a href="/pricing/">compare AI subscription prices in PKR</a> across all categories. Students can explore our curated <a href="/use-cases/ai-tools-for-students/">student-friendly AI tools and thesis software</a>, video creators can browse dedicated <a href="/categories/ai-video/">AI video editing tools and generators</a>, and designers can view <a href="/categories/design/">AI image generator subscriptions and design tools</a>. Before ordering, read our guide on <a href="/blog/where-to-buy-ai-tools-pakistan/">where to buy AI tools in Pakistan</a>.</p>'
            content += plan_table(products)+disclaimer+'<h2>Browse by category</h2>'+links([category_path(c['name']) for c in CONTENT['categories']])
            content += '<h2>Popular tool comparisons</h2>'+links(['/compare/chatgpt-vs-gemini/','/compare/chatgpt-vs-claude/','/compare/canva-vs-adobe/','/compare/capcut-vs-runway/','/compare/leonardo-vs-midjourney/'])
            content += '<h2>Find the right starting point</h2>'+links(['/use-cases/','/use-cases/ai-tools-for-students/','/compare/','/pricing/','/blog/where-to-buy-ai-tools-pakistan/'])
        elif hub == 'pricing':
            selected=products
            content += '<p class="lead-text">Find affordable AI subscriptions in Pakistan with listed PKR prices and local payment methods via JazzCash, Easypaisa, or bank transfer. If you want to explore the complete catalog, visit the <a href="/products/">all tools directory</a>. Looking for academic and thesis discounts? Explore <a href="/use-cases/ai-tools-for-students/">budget-friendly AI tools for students</a>. For specialized creator workflows, check our <a href="/categories/ai-video/">AI video editing subscriptions</a> and <a href="/categories/design/">AI image generation software</a>.</p>'
            content += '<nav aria-label="Price ranges">'+links(['/pricing/#under-1000','/pricing/#under-2000','/pricing/#all-prices']).replace('/pricing/#under-1000</a>','Under PKR 1,000</a>').replace('/pricing/#under-2000</a>','Under PKR 2,000</a>').replace('/pricing/#all-prices</a>','All listed prices</a>')+'</nav>'
            ai_categories={'AI Assistants','AI Video','Design','AI Voice','Development','Productivity'}
            for budget in (1000,2000):
                content += f'<section class="content-block" id="under-{budget}"><h2>AI and creative tools under PKR {budget:,}</h2>'+plan_table([p for p in products if p['price']<budget and p['category'] in ai_categories], f'Offers below PKR {budget:,}')+'</section>'
            content += '<section class="content-block" id="all-prices"><h2>All digital subscription prices</h2>'+plan_table(sorted(products,key=lambda p:p['price']))+disclaimer+'</section>'
            content += faq_html([('Are these official vendor prices?','No. These are AI Tools Zone seller-listed offers in PKR. Confirm the specific access, eligibility, allowance and final price before payment.'),('Are budget offers automatically equivalent to a full-price subscription?','No. Access type and allowances can differ. Compare the complete offer and check official vendor options before choosing.'),('How are PKR prices kept current?','The marketplace maintains its own catalog. A page update is not a stock check; ask support to reconfirm the offer before paying.')]) + links(['/guides/choose-ai-subscription/','/guides/private-vs-shared-access/'])
        elif hub == 'categories':
            cat_cards = []
            for c in CONTENT['categories']:
                c_path = category_path(c['name'])
                c_slug = c['slug']
                c_heading = c['heading']
                c_intro = c['intro'][0]
                c_name = c['name']
                cat_cards.append(f'<article class="editorial-card guide-card"><span class="category-icon"><img src="/assets/categories/{c_slug}.svg" alt="{e(c_name)} category logo" width="40" height="40" loading="lazy"></span><h2><a href="{c_path}">{e(c_heading)}</a></h2><p>{e(c_intro)}</p><a class="guide-cta" href="{c_path}">Browse {e(c_name)} →</a></article>')
            content += '<div class="editorial-grid guide-grid">' + ''.join(cat_cards) + '</div>'
        elif hub == 'blog':
            blog_meta = {
                '/blog/ai-phone-agents-whatsapp-bots-pakistan/': ('BUSINESS AUTOMATION', 'Read automation guide →'),
                '/blog/free-ai-tools-pakistan/': ('FREE WORKFLOWS', 'Explore free tools →'),
                '/blog/ai-tools-for-pakistani-freelancers/': ('FREELANCE DELIVERABLES', 'Read freelancer guide →'),
                '/blog/ai-tools-for-teachers-pakistan/': ('EDUCATION & CLASSROOM', 'Read teacher guide →'),
                '/blog/ai-tools-for-content-creators-pakistan/': ('CREATOR STRATEGY', 'Read creator guide →'),
                '/blog/ai-subscription-vs-api-credits-pakistan/': ('API VS SUBSCRIPTION', 'Compare costs →'),
                '/blog/how-to-pay-for-chatgpt-plus-pakistan/': ('PAYMENT OPTIONS', 'Read payment guide →'),
                '/blog/jazzcash-easypaisa-ai-tools-pakistan/': ('LOCAL WALLET GUIDE', 'Read wallet guide →'),
                '/blog/avoiding-account-bans-shared-ai-tools-pakistan/': ('ACCOUNT SAFETY', 'Read safety guide →'),
                '/blog/chatgpt-plus-vs-gemini-pro-pakistan/': ('MODEL COMPARISON', 'Read comparison →'),
                '/blog/cheap-ai-subscriptions-pakistan/': ('PRICE GUIDE', 'Read cheap AI guide →'),
                '/blog/how-to-earn-money-with-ai-pakistan/': ('FREELANCING', 'Read freelancing guide →'),
                '/blog/where-to-buy-ai-tools-pakistan/': ('BUYER PROTECTION', 'Read safe buying guide →'),
                '/blog/best-ai-image-generators-pakistan/': ('IMAGE GENERATION', 'Compare image tools →'),
                '/blog/best-ai-video-generators-pakistan/': ('VIDEO CREATION', 'Compare video tools →'),
                '/blog/cursor-vs-copilot-pakistan/': ('DEVELOPER TOOLS', 'Compare coding tools →'),
                '/blog/ai-tools-for-pakistani-students-research-thesis/': ('ACADEMIC PLAYBOOK', 'Read student guide →'),
                '/blog/ai-agency-automation-pakistan-n8n-make/': ('AGENCY WORKFLOWS', 'Read agency guide →'),
                '/blog/canva-pro-vs-adobe-creative-cloud-pakistan-freelancers/': ('FREELANCERS', 'Compare design tools →'),
                '/blog/faceless-youtube-automation-ai-tools-pakistan/': ('CREATOR STACK', 'Read YouTube guide →'),
                '/blog/ai-subscription-prices-pakistan/': ('PKR PRICING 2026', 'Read pricing guide →'),
                '/blog/best-ai-tools-for-students-pakistan/': ('STUDENT & RESEARCH', 'Read student guide →'),
                '/blog/cheap-ai-tools-for-students-pakistan/': ('STUDENT & BUDGET', 'Read student guide →'),
                '/blog/deepseek-vs-chatgpt-plus-pakistan/': ('MODEL COMPARISON', 'Compare DeepSeek & ChatGPT →'),
                '/blog/claude-pro-price-in-pakistan/': ('PRICING & BUYING', 'Read Claude price guide →'),
            }
            blog_entries = []
            for a in BLOG['articles']:
                tag, cta = blog_meta.get(a['path'], ('EDITORIAL GUIDE', 'Read guide →'))
                blog_entries.append((a['path'], a['title'], a['summary'], tag, cta))

            hero_blog = f'''<div class="guide-hero">
<p class="eyebrow">AI TOOLS ZONE EDITORIAL BLOG</p>
<p class="lead">Practical, source-linked guides on AI subscriptions, local payment methods (JazzCash, Easypaisa), account security, and creator workflows in Pakistan.</p>
<div class="byline"><span>Reviewed by AI Tools Zone Editorial Team</span><span>Updated November 2026</span><a href="/guides/">Browse all 40+ tool guides &amp; comparisons</a></div>
</div>'''
            content = hero_blog + tiles(blog_entries)
            content += '<section class="content-block"><h2>More practical guides &amp; comparisons</h2><p>Use our dedicated workflow, buying, and comparison hubs to evaluate specific plans. We keep research linked to the right canonical pages instead of cloning duplicate articles.</p>' + links(['/guides/','/compare/','/use-cases/ai-tools-for-students/','/use-cases/ai-tools-for-creators/','/use-cases/ai-tools-for-developers/','/use-cases/ai-tools-for-business/','/categories/ai-assistants/','/categories/ai-video/','/categories/design/','/categories/ai-voice/','/categories/development/','/guides/choose-ai-subscription/','/guides/private-vs-shared-access/','/guides/catalog-methodology/','/pricing/']) + '</section>'
            content += '<p class="offer-note">AI Tools Zone currently lists subscriptions and buying information. Custom bot or phone-agent implementation is not listed as an orderable service.</p>'
            extra = [{'@type':'ItemList','@id':origin+'/blog/#articles','name':'AI Tools Zone practical guides','itemListElement':[{'@type':'ListItem','position':i+1,'name':a['title'],'url':origin+a['path']} for i,a in enumerate(BLOG['articles'])]}]
            publish('/blog/', title, intro, content, selected, extra_schema=extra)
            continue
        elif hub == 'guides':
            all_guides = [
                ('EDITORIAL GUIDE', 'Canva Pro Edu in Pakistan: Features, Pricing & Guide (2026)', 'Design templates, Magic Studio AI, and background remover with Canva Pro in Pakistan. Listed PKR 1,300/yr plan. Contact AI Tools Zone on WhatsApp.', '/products/canva-pro-edu/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'ElevenLabs in Pakistan: Features, Pricing & Guide (2026)', 'Produce realistic voiceovers and voice clones in Pakistan with ElevenLabs. Multi-language text-to-speech for PKR 3,800/mo. Order on WhatsApp via AI Tools Zone.', '/products/elevenlabs/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'Leonardo AI Essential in Pakistan: Features, Pricing & Guide (2026)', 'Generate game assets, concept art, and high-res visuals with Leonardo AI in Pakistan. Includes 8,500 tokens for PKR 1,900. Order on WhatsApp with local payment.', '/products/leonardo-ai-essential/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'Veo 3 Ultra in Pakistan: Features, Pricing & Guide (2026)', 'Create high-definition AI video clips with Veo 3 Ultra in Pakistan. Realistic physics and cinematic camera control for PKR 2,100. Contact us on WhatsApp.', '/products/veo-3-ultra/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'Gemini Pro in Pakistan: Features, Pricing & Guide (2026)', 'Google Gemini Pro in Pakistan for PKR 2,000 per year with Slot access. 2 TB Google One storage and Gemini models. Order on WhatsApp.', '/products/gemini-pro/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'ChatGPT Plus in Pakistan: Features, Pricing & Guide (2026)', "Subscribe to ChatGPT Plus in Pakistan for OpenAI's current models, image generation, and voice mode. Listed PKR 3,000/mo. Order via WhatsApp on AI Tools Zone.", '/products/chatgpt-plus/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'Canva Pro in Pakistan: Features, Team Invites & Pricing Guide (2026)', 'Complete guide to Canva Pro in Pakistan. Review Brand Kits, Magic Studio AI, Invitation vs Lifetime options in PKR, and local payment verification.', '/products/canva-pro-edu/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'NordVPN vs Surfshark in Pakistan: Best VPN for Freelancers (2026)', 'Compare NordVPN vs Surfshark in Pakistan for remote work security, banking access, and streaming. Review local PKR rates with Easypaisa and JazzCash.', '/products/nordvpn/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'Gamma App in Pakistan: AI Presentations & Pitch Decks Guide (2026)', 'How Pakistani professionals and agencies use Gamma App for AI presentations and pitch decks. Review Plus/Pro credits, exports, and PKR payment methods.', '/products/gamma-pro/', 'Read guide →'),
                ('COMPARISON GUIDE', 'Helium 10 vs Semrush vs vidIQ: choose by channel', 'Informational comparison. AI Tools Zone does not list these tools.', '/compare/helium10-vs-semrush-vs-vidiq/', 'Compare tools →'),
                ('HEAD-TO-HEAD COMPARISON', 'ChatGPT Plus vs Claude Pro in Pakistan (2026)', 'Compare OpenAI and Anthropic current models on coding, context windows, PKR pricing, and Easypaisa payment.', '/compare/chatgpt-vs-claude/', 'Compare ChatGPT & Claude →'),
                ('CREATOR COMPARISON', 'CapCut Pro vs Runway Gen-4.5 in Pakistan (2026)', 'Timeline editing vs generative text-to-video AI. Compare CapCut Pro with Runway Gen-4.5 in PKR with local payment.', '/compare/capcut-vs-runway/', 'Compare CapCut & Runway →'),
                ('EDITORIAL GUIDE', 'Grammarly vs QuillBot in Pakistan: Best AI Writing Tools (2026)', 'Compare Grammarly Premium vs QuillBot in Pakistan. Review grammar checks, paraphrasing, thesis writing workflows, and PKR pricing via Easypaisa.', '/compare/grammarly-vs-quillbot-vs-wordai/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'Runway Gen-4.5 in Pakistan: AI Video Generator Guide (2026)', 'Explore Runway Gen-4.5 in Pakistan for high-definition AI cinematography. Compare monthly credits in PKR, camera controls, and local payment methods.', '/compare/capcut-vs-runway/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'HeyGen AI Video in Pakistan: Avatar Creation & Pricing Guide (2026)', 'Complete guide to HeyGen AI video avatars in Pakistan. Review video translation, digital twin generation, and flat PKR pricing via local wallets.', '/categories/ai-video/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'DeepSeek AI in Pakistan: Pricing, Local Access & Guide (2026)', 'How to access DeepSeek V3 and R1 reasoning models in Pakistan. Compare open-weights coding, local PKR pricing, and payment via Easypaisa and JazzCash.', '/blog/ai-subscription-vs-api-credits-pakistan/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'Perplexity AI Pro in Pakistan: Pricing, Search Features & Guide (2026)', 'Complete guide to Perplexity AI Pro in Pakistan. Compare Pro Search, current models in PKR with Easypaisa, JazzCash, and bank transfer.', '/categories/ai-assistants/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'n8n Workflow Automation in Pakistan: Small Business Guide (2026)', 'How Pakistani digital agencies and businesses use n8n for workflow automation. Review visual canvas features, app integrations, and listed PKR plans.', '/products/n8n-starter/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'Lovable vs Replit in Pakistan: Best AI App Builder (2026)', 'Compare Lovable Pro vs Replit Core in Pakistan. Review full-stack AI coding workflows, cloud deployment, and PKR pricing with local payment.', '/compare/replit-vs-lovable/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'ElevenLabs Voice AI in Pakistan: Pricing, Urdu Support & Guide', 'Complete guide to ElevenLabs Voice AI in Pakistan. Review character plans in PKR, Urdu voice cloning, and payment via Easypaisa and JazzCash.', '/products/elevenlabs/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'Top AI Video Generators in Pakistan: CapCut, Veo & Runway (2026)', 'Best AI video generators in Pakistan compared for 2026. Explore CapCut Pro, Google Veo 3 Ultra & ElevenLabs with PKR pricing and WhatsApp delivery.', '/categories/ai-video/', 'Read guide →'),
                ('EDITORIAL GUIDE', 'Best Midjourney Alternatives in Pakistan: Free & Paid (2026)', 'Compare top Midjourney alternatives in Pakistan with PKR pricing. Review Leonardo AI, Adobe Firefly & image generators with Easypaisa and JazzCash payment.', '/products/leonardo-ai-essential/', 'Read guide →'),
                ('IMAGE COMPARISON', 'Leonardo AI vs Midjourney in Pakistan (2026)', 'Compare Leonardo AI vs Midjourney for Pakistani designers. Web canvas vs Discord UI, prompt control, and listed PKR pricing.', '/compare/leonardo-vs-midjourney/', 'Compare Leonardo & Midjourney →'),
                ('PRICE GUIDE', 'AI Tools Price Guide for Pakistan', 'Compare all 20 current listings in PKR, including duration, access type and the checks to make before payment.', '/pricing/', 'Read the price guide →'),
                ('PRICE GUIDE', 'Cheap AI Subscriptions in Pakistan: PKR Prices & Buying Tips (2026)', 'Find cheap AI subscriptions in Pakistan starting under PKR 1,000. Compare real PKR prices for Gemini Pro, CapCut Pro, Canva, and ChatGPT with safe buying advice.', '/blog/cheap-ai-subscriptions-pakistan/', 'Read cheap AI guide →'),
                ('ASSISTANT COMPARISON', 'ChatGPT Plus vs Gemini Pro', 'Choose between two general-purpose AI assistants using tasks, access terms and current Pakistan marketplace listings.', '/compare/chatgpt-vs-gemini/', 'Compare ChatGPT and Gemini →'),
                ('DESIGN COMPARISON', 'Canva Pro vs Figma Pro', 'Understand which design workflow fits content creators, teams, students and product designers.', '/products/figma-pro-private/', 'Compare Canva and Figma →'),
                ('ALTERNATIVES', 'ChatGPT Alternatives in Pakistan', 'Explore high-performance alternatives including Claude Pro, Google Gemini, and specialized coding models.', '/alternatives/chatgpt/', 'Explore ChatGPT alternatives →'),
                ('AUDIENCE GUIDE', 'AI Tools for Pakistani Students', 'Top budget-friendly tools for research, thesis editing, presentations and study productivity with PKR pricing.', '/use-cases/ai-tools-for-students/', 'View student guide →'),
                ('BUSINESS GUIDE', 'AI Tools for Pakistani Businesses', 'Scale marketing, customer communication, and workflow automation for agencies and local businesses.', '/use-cases/ai-tools-for-business/', 'View business guide →'),
                ('CREATOR GUIDE', 'AI Tools for Pakistani Creators', 'Produce viral YouTube shorts, TikToks, Reels, and high-CTR thumbnails using CapCut, Leonardo and Canva.', '/use-cases/ai-tools-for-creators/', 'View creator guide →'),
                ('DEVELOPER GUIDE', 'AI Tools for Pakistani Developers', 'Accelerate coding, API integrations, and app generation using Replit Core, n8n, and Lovable Pro.', '/use-cases/ai-tools-for-developers/', 'View developer guide →'),
                ('PRODUCTIVITY', 'AI Productivity Tools in Pakistan', 'Organize workspaces, automate repetitive tasks, and streamline documentation with Notion Plus and AI workflows.', '/categories/productivity/', 'View productivity guide →'),
                ('PAKISTAN DIRECTORY', 'AI Tools in Pakistan (2026 Directory)', 'Complete directory of tools available with local payment options (Easypaisa, JazzCash, and Bank Transfer).', '/products/', 'Browse directory →'),
                ('SUBSCRIPTION GUIDE', 'AI Subscriptions Pakistan Guide', 'Understand private vs shared workspaces, invitation seats, warranties, and safe subscription activation.', '/guides/private-vs-shared-access/', 'Read subscription guide →'),
                ('PRICING ANALYSIS', 'AI Tools Pricing in PKR', 'Detailed cost breakdown, billing cycles, and value ratings across 20 tools in the Pakistani market.', '/pricing/', 'View pricing breakdown →'),
                ('TOOL SPOTLIGHT', 'Google Gemini Pro Pakistan Guide', '1-year slot access, multimodal capabilities, large context window, and Google Workspace integration.', '/products/gemini-pro/', 'Read Gemini guide →'),
                ('TOOL SPOTLIGHT', 'Canva Pro Pakistan Guide', 'Everything you need to know about Canva Pro Edu, brand kits, AI magic studio, and invitation access.', '/products/canva-pro-edu/', 'Read Canva guide →'),
                ('TOOL SPOTLIGHT', 'CapCut Pro Pakistan Guide', 'Pro video filters, auto-captions, background removal, and 4K 60fps export for Pakistani editors.', '/products/capcut-pro/', 'Read CapCut guide →'),
                ('MODEL SPOTLIGHT', 'Claude Pro Pakistan Guide', 'Complete guide to Claude Pro in Pakistan. Pricing in PKR, payment options and a feature comparison.', '/compare/chatgpt-vs-claude/', 'Read Claude guide →'),
                ('DEVELOPER SPOTLIGHT', 'Cursor AI Pakistan Guide', 'Complete Cursor AI guide for Pakistani developers. Pro pricing in PKR, Easypaisa payment, and Replit vs Copilot comparison.', '/use-cases/ai-tools-for-developers/', 'Read Cursor guide →'),
                ('TOOL SPOTLIGHT', 'Adobe Creative Cloud in Pakistan: Apps, Firefly & Pricing (2026)', 'Complete guide to Adobe Creative Cloud in Pakistan. Full desktop apps, Firefly generative credits, and replacement warranty.', '/products/adobe-creative-cloud/', 'Read Adobe guide →'),
                ('TOOL SPOTLIGHT', 'Netflix Premium in Pakistan: 4K Ultra HD Profiles & Pricing (2026)', 'Complete guide to Netflix Premium 4K Slot – 1 Month Ultra HD in Pakistan. Private profiles, zero screen-limit issues, and Easypaisa renewal.', '/products/netflix-premium-4k/', 'Read Netflix guide →'),
                ('TOOL SPOTLIGHT', 'YouTube Premium in Pakistan: Ad-Free Music & Video Guide (2026)', 'Complete guide to YouTube Premium in Pakistan. Ad-free videos, background audio, YouTube Music, and instant activation.', '/products/youtube-premium/', 'Read YouTube guide →'),
                ('TOOL SPOTLIGHT', 'LinkedIn Premium in Pakistan: InMail Credits & Career Guide (2026)', 'Complete guide to LinkedIn Premium Business in Pakistan. InMail message credits, applicant insights, and competitive salary data.', '/products/linkedin-premium/', 'Read LinkedIn guide →'),
                ('TOOL SPOTLIGHT', 'Windows 11 Pro in Pakistan: Lifetime License Key & Setup Guide (2026)', 'Complete guide to Windows 11 Pro original activation keys in Pakistan. BitLocker encryption, Hyper-V, and instant key delivery.', '/products/windows-11-pro-key/', 'Read Windows guide →'),
                ('TOOL SPOTLIGHT', 'Notion Business in Pakistan: Team Workspace & Notion AI Guide (2026)', 'Complete guide to Notion Business with Notion AI. Team wikis, project boards, databases, and PKR subscription plans.', '/products/notion-business/', 'Read Notion guide →'),
                ('FREELANCING', 'How to Earn Money with AI in Pakistan (2026 Guide)', 'Discover 6 freelancing and agency workflows with AI tools like ChatGPT, Leonardo AI, and CapCut.', '/blog/how-to-earn-money-with-ai-pakistan/', 'Read freelancing guide →'),
                ('BUYER PROTECTION', 'Where to Buy AI Tools Safely in Pakistan (2026)', 'Avoid WhatsApp scams and account bans. How to identify verified AI sellers in Pakistan with JazzCash, Easypaisa, and warranty protection.', '/blog/where-to-buy-ai-tools-pakistan/', 'Read safe buying guide →'),
                ('IMAGE GENERATION', 'Best AI Image Generators in Pakistan (2026)', 'Compare Leonardo AI, Midjourney, and Adobe Firefly for Pakistani designers, agencies, and e-commerce sellers with PKR pricing.', '/blog/best-ai-image-generators-pakistan/', 'Compare image tools →'),
                ('VIDEO CREATION', 'Best AI Video Generators in Pakistan (2026)', 'Compare CapCut Pro, Runway Gen-4.5, and Google Veo 3.1 for Pakistani creators, YouTubers, and TikTokers.', '/blog/best-ai-video-generators-pakistan/', 'Compare video tools →'),
                ('DEVELOPER TOOLS', 'Cursor AI vs GitHub Copilot in Pakistan (2026)', 'Compare the top 2 AI code editors for Pakistani software engineers, freelancers, and computer science students.', '/blog/cursor-vs-copilot-pakistan/', 'Compare coding tools →'),
                ('ACADEMIC PLAYBOOK', 'AI Tools for Pakistani Students: Research & Thesis Playbook (2026)', 'How Pakistani students use AI for research papers and thesis writing while adhering to academic integrity standards. Review budget PKR software tools.', '/blog/ai-tools-for-pakistani-students-research-thesis/', 'Read student guide →'),
                ('AGENCY WORKFLOWS', 'AI Agency Automation in Pakistan: Build Client Workflows with n8n (2026)', 'How Pakistani agencies and developers use n8n workflow automation and WhatsApp bots for client projects.', '/blog/ai-agency-automation-pakistan-n8n-make/', 'Read agency guide →'),
                ('FREELANCERS', 'Canva Pro vs Adobe Creative Cloud in Pakistan: Freelancer Buying Guide (2026)', 'Canva Pro Edu (PKR 1,300 for 1 Year) vs Adobe Creative Cloud (PKR 1,700 for 2 Months) for Pakistani freelance graphic designers. Compare plans, periods and prices.', '/blog/canva-pro-vs-adobe-creative-cloud-pakistan-freelancers/', 'Compare design tools →'),
                ('CREATOR STACK', 'Faceless YouTube Channel Automation with AI in Pakistan (2026 Stack)', 'Complete faceless YouTube production pipeline: ChatGPT Plus, ElevenLabs, Google Veo 3, and CapCut Pro with PKR costs.', '/blog/faceless-youtube-automation-ai-tools-pakistan/', 'Read YouTube guide →')
            ]

            hero_guides = f'''<section class="hero guide-hero-clean">
<p class="eyebrow">AI TOOLS ZONE EDITORIAL DESK &amp; BLOG</p>
<h1>Practical AI tool guides &amp; blog for Pakistan.</h1>
<p class="lead">Use current marketplace data, direct comparisons and official product sources to choose the right tool before you order. Every guide separates vendor features from AI Tools Zone marketplace terms.</p>
<div class="byline"><span>Reviewed by AI Tools Zone Editorial Team</span><span>Updated November 2026</span><a href="/guides/catalog-methodology/">Our review method</a></div>
</section>'''

            grid_cards = []
            for tag, g_title, g_desc, g_href, g_cta in all_guides:
                grid_cards.append(f'<article class="guide-card"><p class="eyebrow">{e(tag)}</p><h2><a href="{g_href}">{e(g_title)}</a></h2><p>{e(g_desc)}</p><a class="guide-cta" href="{g_href}">{e(g_cta)}</a></article>')
            grid_html = '<section class="guide-grid">' + ''.join(grid_cards) + '</section>'

            layout_html = f'''<section class="layout">
<article class="article">
<h2 id="what-makes-these-guides-useful">What makes these Pakistan AI tool guides useful?</h2>
<div class="answer"><strong>Short answer:</strong> each guide combines the marketplace details a buyer can verify—PKR price, duration, access type, delivery estimate and warranty—with links to the vendor’s official product information. That keeps the decision clear without presenting a marketplace offer as an official vendor plan.</div>
<p>AI subscriptions are difficult to compare when prices, billing periods and access arrangements are mixed together. A low price does not automatically mean better value. A one-month private plan, a shared workspace, an invitation-based seat and a lifetime license key are different products with different risks. Our guides put those facts next to each other and explain what questions to ask before sending payment.</p>
<h2 id="how-we-research-and-update-the-guides">How we research and update the guides</h2>
<p>AI Tools Zone records its own listed marketplace price and fulfillment terms as first-party information. Features are checked against official sources such as OpenAI, Google, Canva and Figma. We show a review date, link to the relevant product pages and avoid inventing customer ratings. If a vendor changes its product, the vendor page is authoritative for features; the WhatsApp team confirms current marketplace availability and exact access conditions before payment.</p>
<p>Comparisons are organized by real tasks: writing, research, coding, image creation, presentations, social content, interface design and team collaboration. This is more useful than declaring one tool universally “best.” A creator preparing daily social posts may need a different workflow from a product designer maintaining a component library.</p>
<h2 id="start-with-the-right-question">Start with the right question</h2>
<ul class="checklist">
<li>What outcome do you need: writing, video, images, voice, coding, design or productivity?</li>
<li>Do you require private access, or are invitation/shared terms acceptable?</li>
<li>How long do you need the plan, and what is the effective monthly cost?</li>
<li>Does the listed warranty cover your intended use?</li>
<li>Have current availability, payment route and delivery time been confirmed before payment?</li>
</ul>
<div class="cta"><a class="button button-lime" href="/products/">Browse all 20 tools</a><a class="button button-outline" href="/guides/private-vs-shared-access/">Understand access types</a></div>
</article>
<aside class="toc">
<strong>ON THIS PAGE</strong>
<a href="#what-makes-these-guides-useful">Why guides are useful</a>
<a href="#how-we-research-and-update-the-guides">How we research</a>
<a href="#start-with-the-right-question">Key questions</a>
<a href="/guides/private-vs-shared-access/">Understand access types</a>
<a href="/pricing/">Compare PKR pricing</a>
</aside>
</section>'''

            content = hero_guides + grid_html + layout_html

            extra = [{
                '@type': 'ItemList',
                '@id': origin + '/guides/#all-guides',
                'name': 'AI Tools Zone Pakistan Guides & Comparisons Directory',
                'itemListElement': [
                    {'@type': 'ListItem', 'position': i + 1, 'name': item[1], 'url': origin + item[3]}
                    for i, item in enumerate(all_guides)
                ]
            }]
            publish('/guides/', title, intro, content, selected, extra_schema=extra)
            continue
        else:
            content += tiles([(p['path'],p['title'],p['answer']) for p in CONTENT['pages'] if p['type']==hub])
            content += '<section class="content-block"><h2>From a shortlist to a confirmed plan</h2><p>Open the product page for the listed price, duration, access, delivery estimate and replacement coverage. Discuss your requirements on WhatsApp before paying. These guides reflect buying considerations, not hands-on testing or vendor endorsements.</p>'+links(['/products/','/pricing/','/guides/choose-ai-subscription/'])+'</section>'
        publish('/'+hub+'/',title,intro,content,selected)
    return paths

class ContentFingerprint(HTMLParser):
    """Hash meaningful text/links/structured data, ignoring asset cache busts and layout."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts=[]
        self.ignore=False
        self.json_script=False
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if tag in ('style','script'):
            self.json_script=tag=='script' and attrs.get('type')=='application/ld+json'
            self.ignore=not self.json_script
        if tag=='a': self.parts.append(attrs.get('href',''))
        if tag=='meta' and attrs.get('name') in ('description','robots'): self.parts.append(attrs.get('content',''))
        if tag=='link' and attrs.get('rel')=='canonical': self.parts.append(attrs.get('href',''))
        if tag=='img': self.parts.append(attrs.get('alt',''))
    def handle_endtag(self, tag):
        if tag in ('style','script'): self.ignore=False; self.json_script=False
    def handle_data(self, data):
        if not self.ignore:
            text=' '.join(data.split())
            text=re.sub(r'© \d{4}', '© YEAR', text)
            if text: self.parts.append(text)

def build_llms_txt(origin, products):
    lines=[
        "# AI Tools Zone\n\n",
        "> Independent digital marketplace for AI tools and digital subscriptions in Pakistan, offering seller-listed PKR prices and WhatsApp ordering.\n\n",
        "Compare current listings by price, duration and access type. Confirm availability, included limits and final price before payment.\n\n",
        "## Key Store Sections\n\n",
        f"- [Current offers]({origin}/products/): {len(products)} currently active catalog listings.\n",
        f"- [PKR pricing]({origin}/pricing/): Compare listed offers and plan terms.\n",
        f"- [Buy AI Tools in Pakistan]({origin}/buy-ai-tools-in-pakistan/): Buying guide for AI accounts, access models, and PKR payments.\n",
        f"- [How to Buy ChatGPT Plus in Pakistan]({origin}/how-to-buy-chatgpt-plus-in-pakistan/): Complete purchasing guide for ChatGPT Plus subscriptions in PKR.\n",
        f"- [Best AI Tools for Students in Pakistan]({origin}/best-ai-tools-for-students-pakistan/): Guide to affordable AI tools for students across 9 academic workflows.\n",
        f"- [AI Video Editing Tools in Pakistan]({origin}/ai-video-editing-tools-pakistan/): Review of top AI video editors with PKR prices.\n",
        f"- [AI Image Generator Subscriptions in Pakistan]({origin}/ai-image-generator-subscriptions-pakistan/): Commercial image generation subscriptions and licensing.\n",
        f"- [AI Subscription Prices in Pakistan]({origin}/blog/ai-subscription-prices-pakistan/): 2026 PKR price guide, access tiers and payment methods.\n",
        f"- [Best AI Tools for Students in Pakistan]({origin}/blog/best-ai-tools-for-students-pakistan/): Academic research workflows and HEC ethical compliance guide.\n",
        f"- [Cheap AI Tools for Students in Pakistan]({origin}/blog/cheap-ai-tools-for-students-pakistan/): 2026 student guide comparing affordable AI tools, free tiers, and PKR subscription prices.\n",
        f"- [Compare tools]({origin}/compare/): Read workflow comparisons and selection notes.\n",
        f"- [Categories]({origin}/categories/): Browse offers by category.\n",
        f"- [Buying guides]({origin}/guides/): Review access and buying questions.\n",
        f"- [Frequently Asked Questions (FAQs)]({origin}/faq/): Storewide ordering, payment methods, activation and warranties.\n",
        f"- [About and WhatsApp support]({origin}/about/): Contact and ordering information.\n",
        f"- [Terms and warranty]({origin}/terms/): Read ordering and support terms.\n\n",
        "## Current listings\n\n",
    ]
    for product in products:
        lines.append(f"- [{product['name']}]({origin}/products/{product['slug']}/): {product['category']}; PKR {product['price']:,}; {product['duration']}; {product['access']} access. Confirm current terms before ordering.\n")
    lines.extend(["\n## Full catalog manifest\n\n",f"- [Full catalog and offer specifications]({origin}/llms-full.txt): details for {len(products)} current listings.\n"])
    return ''.join(lines)

def build_llms_full_txt(products, origin):
    lines = [
        "# AI Tools Zone - Full Catalog & Offer Specifications",
        "",
        "> Independent digital marketplace for AI tools and digital subscriptions in Pakistan.",
        f"> Origin: {origin}",
        f"> Customer Support: WhatsApp +{WHATSAPP_NUMBER}",
        "> Accepted Payment Methods: JazzCash, Easypaisa, Bank Transfer (arranged in chat)",
        "",
        f"## Product Catalog ({len(products)} Seller-Listed Offers in PKR)",
        ""
    ]
    for p in products:
        lines.append(f"### {p['name']}")
        lines.append(f"- **URL**: {origin}/products/{p['slug']}/")
        lines.append(f"- **Category**: {p['category']}")
        lines.append(f"- **Current seller-listed price**: PKR {p['price']:,}")
        if p.get('regularPrice'):
            lines.append(f"- **Regular price used for the promotion**: PKR {p['regularPrice']:,}")
        lines.append(f"- **Duration / Allowance**: {p['duration']}")
        lines.append(f"- **Access Type**: {p['access']}")
        lines.append(f"- **Delivery Estimate**: {p['delivery']}")
        lines.append(f"- **Replacement Warranty**: {p['warranty']}")
        if p.get('bestFor'):
            lines.append(f"- **Best For**: {', '.join(p['bestFor'])}")
        lines.append(f"- **Description**: {p['description']}")
        if p.get('features'):
            features = '; '.join(p['features'])
            lines.append(f"- **Included Features**: {features}")
        if p.get('vendor'):
            lines.append(f"- **Official Vendor**: {p['vendor']}")
        lines.append("")
    return "\n".join(lines) + "\n"

def finalize(paths, origin, write, products=None):
    state_path=ROOT/'data/page-state.json'
    previous=json.loads(state_path.read_text(encoding='utf-8')) if state_path.exists() else {}
    state={}
    for path in paths:
        html=(ROOT/(path.strip('/')+'/index.html' if path!='/' else 'index.html')).read_text(encoding='utf-8')
        parser=ContentFingerprint(); parser.feed(html)
        digest=hashlib.sha256('\n'.join(parser.parts).encode()).hexdigest()
        old=previous.get(path,{})
        state[path]={'sha256':digest,'lastmod':old['lastmod'] if old.get('sha256')==digest else content_date().isoformat()}
    write('data/page-state.json',json.dumps(state,indent=2)+'\n')
    write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{origin}{path}</loc><lastmod>{state[path]["lastmod"]}</lastmod></url>\n' for path in paths)+'</urlset>\n')
    robots_txt = (
        "# Public search discovery; this file is not access control.\n"
        "User-agent: *\n"
        "Content-Signal: search=yes, ai-input=yes, ai-train=no\n"
        "Allow: /\n\n"
        "# Dedicated AI search engines (for live search citations and answers)\n"
        "User-agent: OAI-SearchBot\n"
        "Allow: /\n\n"
        "User-agent: PerplexityBot\n"
        "Allow: /\n\n"
        "User-agent: Claude-SearchBot\n"
        "Allow: /\n\n"
        "# Model-training policy is independent of search discovery.\n"
        "# Preserve the existing ClaudeBot allowance; it is a training crawler.\n"
        "User-agent: ClaudeBot\n"
        "Allow: /\n\n"
        "User-agent: GPTBot\n"
        "Disallow: /\n\n"
        f"Sitemap: {origin}/sitemap.xml\n"
    )
    write('robots.txt', robots_txt)
    write('llms.txt', build_llms_txt(origin, products or []))
    if products is None:
        cat_file = ROOT/'data/catalog.json'
        if cat_file.is_file():
            try:
                products = json.loads(cat_file.read_text(encoding='utf-8'))
            except Exception:
                products = []
    if products:
        def normalize_desc(p):
            dur = p['duration']
            acc = p['access']
            deliv = p['delivery'].replace('–', ' to ').replace('-', ' to ')
            if 'min' in deliv and 'minute' not in deliv:
                deliv = deliv.replace('min', 'minutes')
            warr = p['warranty']
            price = f"{p['price']:,}"
            base = p.get('description', '').strip()
            for marker in ['AI Tools Zone sells', 'Delivery takes', 'Warranty:']:
                if marker in base:
                    base = base.split(marker)[0].strip()
            prefix = base.strip()
            if prefix and not prefix.endswith('.'):
                prefix += '.'
            if dur == "1 Month":
                dur_str = "per month"
            elif dur == "1 Year":
                dur_str = "per year"
            elif dur == "2 Years":
                dur_str = "for 2 years"
            elif dur == "2 Months":
                dur_str = "for 2 months"
            elif dur == "3 Months":
                dur_str = "for 3 months"
            elif dur == "6 Months":
                dur_str = "for 6 months"
            elif dur == "Lifetime":
                dur_str = "with lifetime validity"
            elif "Credits" in dur:
                dur_str = f"for {dur}"
            elif dur == "Confirm before ordering":
                dur_str = "with duration confirmed before ordering"
            else:
                dur_str = f"for {dur}"
            acc_map = {
                'Private': 'private access',
                'Shared': 'shared access',
                'Invitation': 'invitation access',
                'License Key': 'license key access'
            }
            acc_str = acc_map.get(acc, f"{acc.lower()} access")
            if warr == "No Warranty":
                warr_str = "The listing carries no replacement warranty."
            elif warr == "7 Days":
                warr_str = "Warranty: 7 days."
            elif warr == "30 Days":
                warr_str = "Warranty: 30 days."
            else:
                warr_str = f"Warranty: {warr.lower()}."
            if dur == "Confirm before ordering":
                commercial = f"AI Tools Zone sells it for PKR {price} with {acc_str} and duration confirmed before ordering. Delivery takes {deliv}. {warr_str}"
            else:
                commercial = f"AI Tools Zone sells it for PKR {price} {dur_str} with {acc_str}. Delivery takes {deliv}. {warr_str}"
            return f"{prefix} {commercial}" if prefix else commercial
        for p in products:
            p['description'] = normalize_desc(p)
        write('llms-full.txt', build_llms_full_txt(products, origin))
