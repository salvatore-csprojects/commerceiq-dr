"""Optional browser QA: pip install -r requirements-dev.txt; playwright install chromium."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]

def main():
    errors=[]
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={'width':1440,'height':1050},device_scale_factor=1)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((ROOT/'dashboards/commerceiq.html').as_uri())
        page.wait_for_selector('#category-table tbody tr')
        assert page.locator('#category-table tbody tr').count()==74
        page.screenshot(path=str(ROOT/'reports/dashboard_desktop.png'),full_page=True)
        page.select_option('#catfilter','Candidata comercial')
        assert 0<page.locator('#category-table tbody tr').count()<74
        with page.expect_download() as info:page.click('#download')
        assert info.value.suggested_filename.endswith('.csv')
        for tab in ['trend','ops','customers','ml','method','overview']:
            page.click(f'[data-tab="{tab}"]')
            assert page.locator('#'+tab).is_visible()
        page.click('[data-tab="trend"]')
        page.select_option('#trendcat','relogios_presentes')
        assert page.locator('#month-table tbody tr').count()==18
        page.set_viewport_size({'width':390,'height':844})
        page.click('[data-tab="overview"]')
        page.select_option('#catfilter','all')
        assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
        page.screenshot(path=str(ROOT/'reports/dashboard_mobile.png'),full_page=True)
        assert not errors,errors
        browser.close()
    result={'status':'passed','browser':'Chromium','tabs_tested':6,'categories':74,'monthly_rows':18,
            'filter_and_csv_download':True,'desktop_and_mobile':True,'javascript_errors':errors}
    (ROOT/'reports/browser_validation.json').write_text(json.dumps(result,indent=2))
    print('Dashboard QA: 6 tabs, filters, CSV download, 18-month chart, mobile layout; no JavaScript errors.')

if __name__=='__main__':main()
