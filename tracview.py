import playwright.sync_api
import pytest
@pytest.mark.kitchen
def test_amazon(page:playwright.sync_api.Page):
    print("Testcase 1")  
    page.goto("https://www.amazon.in")
    print("Testcase 2")
    page.locator(".nav-a[href='/Home-Kitchen/b/?ie=UTF8&node=976442031&ref_=nav_cs_home']").click()
    print("Testcase 3")
    page.get_by_text("//div[@class='a-container octopus-page-style']//ul[2]//li[3]//a[1]").click()
    page.wait_for_timeout(5000)
    page.keyboard.press("ArrowDown")
    page.wait_for_timeout(5000)
    print("done")
@pytest.mark.mobile
def test_mobile(page: playwright.sync_api.Page):
    print("Testcase 1")
    page.goto("https://www.amazon.in")
    print("TEstcase 2")
    page.get_by_text("Mobiles").click()
    page.wait_for_timeout(5000)
    print("3")
    a=page.locator("//span[@dir='auto'][normalize-space()='Electronics']")
    a.click()
    b=page.get_by_alt_text("Headphones")
    b.click()
    #c=page.locator("//span[@class='a-size-base a-color-base'][normalize-space()='boAt']")
    #c.click()
    d=page.locator("//span[@class='a-size-base a-color-base'][normalize-space()='Sony']")
    d.click()
    e=page.locator("//img[@alt='Sony WI-C100 Wireless in Ear Headphones with Customizable Equalizer for Deep Bass & 25 Hrs Battery,DSEE-Upscale,Splash Pro...']")
    e.click()
    page.wait_for_timeout(5000)
    
