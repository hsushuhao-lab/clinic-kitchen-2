"""R11 M6 acceptance: doctor select + deliberate prep + manual wok + serve/delivery/result + timeout failure."""
import argparse,json
from io import BytesIO
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright,expect

parser=argparse.ArgumentParser()
parser.add_argument('--base-url',required=True)
parser.add_argument('--output',default='qa/current/r11')
args=parser.parse_args()
out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
checks=[];errors=[];failed=[]

def done(name):checks.append({'name':name,'status':'PASS'});print('PASS:',name,flush=True)
def snap(page):return page.evaluate('CKR11.snapshot()')
def wait_stage(page,stage):page.wait_for_function('(s)=>window.CKR11&&CKR11.snapshot().stage===s&&!CKR11.snapshot().traveling',arg=stage,timeout=20000)
def portion_selector(food,value):return f'.portion-btn[data-food="{food}"][data-portion="{value}"]'

def review_order(page,wrong_note=False):
    current=snap(page)
    patient=current['patient']
    expect(page.locator('.visit-dialogue blockquote')).to_contain_text(patient['openingLine'])
    expect(page.locator('#consultConfirmBtn')).to_have_count(0)
    expect(page.locator('.visit-ticket')).to_contain_text(f"{current['ticket']:03d} 號餐單 · {patient['name']}")
    flavor=('正常辣' if patient['spicy']=='正常' else '重辣')+' · '+('加蔥' if patient['scallion'] else '不加蔥')
    sides=patient['rice']+' · '+('附味噌湯' if patient['miso'] else '不附湯')
    expected={'flavor':(flavor,patient['flavorAnswer']),'sides':(sides,patient['sideAnswer'])}
    topic_order=['sides','flavor'] if current['ticket']%2 else ['flavor','sides']
    for index,topic in enumerate(topic_order):
        label,answer=expected[topic]
        expect(page.locator('#consultConfirmBtn')).to_have_count(0)
        page.locator(f'[data-topic="{topic}"]').click()
        expect(page.locator('.visit-dialogue blockquote')).to_contain_text(answer)
        options=page.locator('.note-option')
        if wrong_note and index==0:
            options.filter(has_not_text=label).first.click()
            expect(page.locator('.visit-feedback')).to_contain_text('幫我記')
            expect(page.locator(f'[data-note="{topic}"]')).to_have_text('待記錄')
            page.screenshot(path=str(out/'desktop-interview-correction.png'))
            page.locator(f'[data-topic="{topic_order[1]}"]').click()
            page.locator(f'[data-topic="{topic}"]').click()
        page.get_by_role('button',name=label,exact=True).click()
        expect(page.locator(f'[data-note="{topic}"]')).to_have_text(label)
    expect(page.locator('#consultConfirmBtn')).to_be_focused()

def read_amounts(page):
    page.locator('.visit-recipe summary').click()
    return dict(item.rsplit(' ',1) for item in page.locator('.visit-recipe p').inner_text().split('、'))

def fill_rapid_order(page,amounts):
    wait_stage(page,'arcade')
    portions={'0份':'0','半份':'0.5','1份':'1'}
    for lane in page.locator('.rapid-lane').all():
        name=lane.locator('.rapid-food-name').inner_text()
        lane.locator(f'[data-portion="{portions[amounts[name]]}"]').click()

def swipe_pan(page,touch,dx,dy,cancel=False):
    pan=page.locator('button.toss-surface')
    pan.scroll_into_view_if_needed();rect=pan.bounding_box()
    x=rect['x']+rect['width']*.5;y=rect['y']+rect['height']*.65
    def dispatch(kind,points):touch.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':points})
    dispatch('touchStart',[{'x':x,'y':y}])
    dispatch('touchMove',[{'x':x+dx,'y':y+dy}])
    if dy<=-30:
        assert pan.locator('.pan-rig').evaluate("el=>parseFloat(el.style.getPropertyValue('--pull'))<0")
    dispatch('touchCancel' if cancel else 'touchEnd',[])

try:
  with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1536,'height':1024});page.set_default_timeout(20000)
    page.on('pageerror',lambda e:errors.append(str(e)));page.on('response',lambda r:failed.append(f'{r.status} {r.url}') if r.status>=400 else None)
    res=page.goto(args.base_url,wait_until='networkidle');assert res and res.status==200
    page.wait_for_function("()=>window.CKR11&&window.CKR11World&&CKR11.snapshot().version==='R11_INTERACTIVE_KITCHEN_M7'&&CKR11World.snapshot().ready",timeout=30000)

    expect(page.locator('#introOverlay')).to_be_visible()
    page.wait_for_function("()=>CKR11.snapshot().cgReady.opening&&CKR11.snapshot().cgReady.clear",timeout=30000)
    intro_paths=[None,'clinic_scene.webp','clinic_scene.webp','clinic_scene.webp','room-back.webp','cooking_scene.webp']
    assert page.locator('#introProgress i').count()==len(intro_paths)
    for step,path in enumerate(intro_paths):
        assert snap(page)['introStep']==step
        page.wait_for_function("()=>introArt.complete&&introArt.naturalWidth>0&&introArt.currentSrc===introArt.src")
        src=page.locator('#introArt').get_attribute('src')
        if step==0: assert src.startswith('data:image/webp;base64,')
        else:
            assert path in src
            response=page.request.get(page.locator('#introArt').evaluate('image => image.currentSrc'))
            with Image.open(BytesIO(response.body())) as shot:shot.load()
        if step==2:expect(page.locator('#introSceneProp')).to_contain_text('001')
        if step==4:expect(page.locator('.walking-doctor')).to_be_visible()
        assert page.locator('#introTitle').evaluate("el=>parseFloat(getComputedStyle(el).fontSize)")>=38
        if step in (1,2,3,4):page.wait_for_timeout(1350)
        page.screenshot(path=str(out/f'desktop-intro-{step}.png'))
        page.locator('#introNextBtn').click()
    expect(page.locator('#introOverlay')).to_be_hidden();assert snap(page)['introFinished'] is True and snap(page)['introSeen'] is True
    assert page.evaluate("()=>localStorage.getItem('clinic_kitchen_intro_seen_visit_story')")=='true'
    page.reload(wait_until='networkidle');page.wait_for_function("()=>window.CKR11&&CKR11World.snapshot().ready")
    expect(page.locator('#introOverlay')).to_be_visible();assert snap(page)['introStep']==0 and snap(page)['introSeen'] is True
    page.locator('#introNextBtn').click();expect(page.locator('#introOverlay')).to_be_hidden()
    page.locator('#introReplayBtn').click();expect(page.locator('#introOverlay')).to_be_visible();page.locator('#introNextBtn').click();assert snap(page)['introStep']==1
    page.wait_for_function("()=>CKR11.snapshot().introStep===2",timeout=8000)
    page.locator('#introSkipBtn').click();expect(page.locator('#introOverlay')).to_be_hidden()
    done('intro persists: returning players keep title screen, PRESS START skips story, replay remains available')

    page.locator('.shift-settings summary').click()
    assert page.locator('.mode-btn').count()==2 and snap(page)['mode']=='rapid'
    assert 'RAPID ORDER ARCADE' in page.locator('[data-mode="rapid"]').inner_text()
    page.locator('[data-mode="classic"]').click();assert snap(page)['mode']=='classic'
    done('Rapid Arcade is the default mode and Classic Shift remains available')

    assert page.locator('.difficulty-btn').count()==3
    easy_rate=snap(page)['irritationRate']
    page.locator('[data-difficulty="normal"]').click();assert snap(page)['difficulty']=='normal'
    page.locator('.rx-card-panel summary').click()
    assert '分' in page.locator('#prescriptionGrid').inner_text() and '建議' not in page.locator('#prescriptionGrid').inner_text()
    first_clue=page.locator('#prescriptionGrid .rx-chip').first
    assert first_clue.locator('.clue-food').count()==1 and first_clue.locator('.clue-symptom').count()==1
    page.locator('[data-difficulty="hard"]').click();assert snap(page)['difficulty']=='hard'
    hard_rate=snap(page)['irritationRate'];assert abs(hard_rate/easy_rate-1.20)<0.02,(easy_rate,hard_rate)
    assert '分' in page.locator('#prescriptionGrid').inner_text() and '建議' not in page.locator('#prescriptionGrid').inner_text()
    page.locator('[data-difficulty="easy"]').click();assert snap(page)['difficulty']=='easy'
    assert page.locator('#symptomList .symptom-bar').count()==7
    page.locator('.rx-card-panel summary').click()
    done('all difficulties show ingredient severity scores while HARD pressure remains exactly +20%')

    assert page.locator('.doctor-card').count()==3
    for doctor in ['speed','heat','strategy']:
        art=page.locator(f'.doctor-card[data-doctor="{doctor}"] .doctor-art')
        expect(art).to_be_visible()
        assert f'assets/r11/doctors/doctor_{doctor}.webp' in art.get_attribute('src')
    page.wait_for_function("()=>Array.from(document.querySelectorAll('.doctor-art')).every(x=>x.complete&&x.naturalWidth>0)")
    assert '+50%' in page.locator('[data-doctor="heat"]').inner_text()
    assert '偏差扣分降低' in page.locator('[data-doctor="strategy"]').inner_text()
    page.screenshot(path=str(out/'desktop-doctor-select.png'),full_page=True);done('three doctors expose distinct SPEED / HEAT / STRATEGY mechanics')
    expect(page.locator('#soundToggle')).to_be_visible()
    page.locator('[data-doctor="heat"]').click();wait_stage(page,'consult');assert snap(page)['doctor']=='heat' and snap(page)['difficulty']=='easy' and snap(page)['world']['doctor']=='heat' and snap(page)['musicEnabled'] is True
    portrait=page.locator('#patientPortrait');expect(portrait).to_be_visible();assert portrait.get_attribute('src').endswith('/office.webp');page.wait_for_function("()=>patientPortrait.complete&&patientPortrait.naturalWidth>0")
    expect(page.locator('#visitCut')).to_be_visible()
    expect(page.locator('#cutTitle')).to_contain_text('上班族')
    page.locator('#visitCut button').click()
    review_order(page,wrong_note=True)
    page.wait_for_timeout(900)
    assert snap(page)['irritation']==0 and not snap(page)['cutInActive']
    page.screenshot(path=str(out/'desktop-consult-order.png'))
    page.locator('#consultConfirmBtn').press('Enter')
    expect(page.locator('#cutTitle')).to_have_text('餐單送達')
    assert snap(page)['irritation']==0
    page.keyboard.press('Escape');wait_stage(page,'prep')
    expect(page.locator('#patientNoteTitle')).to_contain_text('餐單')
    expect(page.locator('#patientComplaint')).to_contain_text('豆腐 1份、絞肉 1份')
    done('classic consultation records the patient order, gives time to read and hands the ticket to prep')
    assert page.evaluate("()=>CKR11.__qaTriggerInterference('「工程驗收：病人正在催單！」')").startswith('「工程驗收')
    expect(page.locator('#patientInterference')).to_be_visible()
    done('patient interference bubble can interrupt the active shift without pausing gameplay')
    assert page.locator('.stage-head h1').evaluate("el=>parseFloat(getComputedStyle(el).fontSize)")>=29
    assert page.locator('#patientComplaint').evaluate("el=>parseFloat(getComputedStyle(el).fontSize)")>=16
    for level in [55,75,90]:
        assert page.evaluate("(l)=>CKR11.__qaTriggerComplaint(l)",level)
        expect(page.locator('#eventOverlay')).to_be_visible()
        assert page.locator('#eventArt').get_attribute('src').endswith('/office.webp')
        expect(page.locator('#eventKicker')).to_contain_text(str(level)+'%')
        page.wait_for_function("()=>eventArt.complete&&eventArt.naturalWidth>0")
        assert page.locator('#eventTitle').evaluate("el=>parseFloat(getComputedStyle(el).fontSize)")>=26
        page.locator('#eventDismissBtn').click();expect(page.locator('#eventOverlay')).to_be_hidden()
    done('larger typography, tension music UI and all three patient complaint cut-ins are active')

    before=snap(page)['irritation'];page.wait_for_timeout(900);assert snap(page)['irritation']>before+.2
    page.evaluate('CKR11.__qaSetHidden(true)');paused=snap(page)['irritation'];page.wait_for_timeout(700);assert abs(snap(page)['irritation']-paused)<.08;page.evaluate('CKR11.__qaSetHidden(false)');done('patient timer runs and hidden-tab pause works')

    assert page.locator('.ingredient-card').count()==7
    for food in ['tofu','pork','douban','garlic','scallion','chili','pepper']:assert page.locator(f'.ingredient-card[data-food="{food}"] .portion-btn').count()==3
    tofu_text=page.locator('.ingredient-card[data-food="tofu"]').inner_text();assert 'Sleep' in tofu_text and '75分' in tofu_text and '建議' not in tofu_text,tofu_text
    pork_text=page.locator('.ingredient-card[data-food="pork"]').inner_text();assert 'Appetite' in pork_text and '25分' in pork_text and '建議' not in pork_text,pork_text
    assert '0–40' not in page.locator('.stage-shell').inner_text() and '41–70' not in page.locator('.stage-shell').inner_text()
    assert page.locator('.fixed-pill').count()==0;done('PREP shows one symptom score per ingredient without exposing the portion answer')
    for value,count in [('0',0),('0.5',2),('1',4)]:
        page.locator(portion_selector('tofu',value)).click()
        expect(page.locator('.board-pile .food-piece')).to_have_count(count)
    for card in page.locator('.measure-card').all():card.locator('[data-portion="0"]').click()
    expect(page.locator('#prepDoneBtn')).to_be_disabled()
    expect(page.locator('#prepDoneBtn')).to_contain_text('盤裡是空的')
    pres=snap(page)['prescription']
    for food,target in pres['portions'].items():
        value='0.5' if target==0.5 else str(int(target));page.locator(portion_selector(food,value)).click()
    page.locator('#prepDoneBtn').click();wait_stage(page,'wok');assert snap(page)['prepResult']['fidelity']==100 and snap(page)['prepResult']['gateB_pass'];done('R11 rules evaluator gives correct manual PREP 100 fidelity')

    assert snap(page)['heatLevel']=='off' and snap(page)['stirCount']==0 and snap(page)['wokPhase']=='heat'
    page.wait_for_timeout(500);assert snap(page)['stirCount']==0 and snap(page)['simmerSeconds']==0
    page.locator('.heat-btn[data-heat="medium"]').click();assert snap(page)['wokPhase']=='drop'
    batch_count=snap(page)['wokBatchCount'];assert batch_count>=2
    for i in range(batch_count):
        expect(page.locator('#dropIngredientBtn')).to_be_enabled();page.locator('#dropIngredientBtn').click();page.wait_for_timeout(430)
        assert snap(page)['dropIndex']==i+1
    assert snap(page)['wokPhase']=='stir'
    for food,target in pres['portions'].items():
        expect(page.locator(f'.pan-contents [data-food="{food}"]')).to_have_count(int(target*4))
    schedule=snap(page)['eventSchedule'];assert len(schedule)==2 and schedule[0]['stir'] in [2,3] and schedule[1]['stir'] in [4,5]
    page.evaluate("()=>CKR11.__qaSetEventSchedule(3,5)")
    pan=page.locator('button.toss-surface');pan.scroll_into_view_if_needed();rect=pan.bounding_box()
    x=rect['x']+rect['width']*.5;y=rect['y']+rect['height']*.65
    page.mouse.move(x,y);page.mouse.down();page.mouse.move(x,y-82,steps=4);page.mouse.up()
    assert snap(page)['stirCount']==1
    page.locator('#stirBtn').click();page.wait_for_timeout(150);assert snap(page)['stirCount']==2 and snap(page)['combo']==0 and snap(page)['lastStirTiming']=='fast'
    for expected in range(3,7):
        page.wait_for_timeout(320)
        page.locator('#stirBtn').click();page.wait_for_timeout(120);assert snap(page)['stirCount']==expected
        if page.locator('#rescueBtn').count():
            page.locator('#rescueBtn').click();page.wait_for_timeout(120)
    assert snap(page)['maxCombo']>=3 and snap(page)['rescuedEvents']==2
    assert page.locator('.sizzle-particles b').count()==12
    done('WOK uses per-round event schedule and <300ms spam becomes TOO FAST with combo reset')

    page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(250)
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
    expect(page.locator('#mobilePatientPeek')).to_be_visible();page.wait_for_function("()=>mobilePatientPortrait.complete&&mobilePatientPortrait.naturalWidth>0")
    assert '上班族' in page.locator('#mobilePatientPeek').inner_text()
    assert page.locator('.wok-main-action-slot .wok-action').count()==1
    box=page.locator('#startSimmerBtn').bounding_box();assert box and box['height']>=54
    page.locator('#startSimmerBtn').click();page.wait_for_timeout(4700);sec=snap(page)['simmerSeconds'];assert 4.3<=sec<=5.6,sec
    page.locator('#finishSimmerBtn').click();wait_stage(page,'serve')
    result=snap(page)['cookingResult'];assert result and result['simmerKey']=='perfect' and result['cookingQuality']>=75,result
    assert result['ingredientTimingScore']>=90 and result['comboScore']>=50 and result['rescueScore']==100,result
    assert snap(page)['world']['stage']=='serve' and snap(page)['world']['x']>.8
    page.screenshot(path=str(out/'mobile-serve.png'),full_page=True);done('manual PERFECT simmer travels to SERVE on mobile')

    page.locator('#riceHalfBtn').click();half_src=page.locator('#trayRice').get_attribute('src')
    page.locator('#riceFullBtn').click();full_src=page.locator('#trayRice').get_attribute('src');assert half_src!=full_src
    page.locator('#misoYesBtn').click();expect(page.locator('#traySoup')).to_be_visible()
    page.locator('#misoNoBtn').click();expect(page.locator('#trayNoSoup')).to_be_visible()
    page.locator('#riceHalfBtn' if pres['rice']=='半碗飯' else '#riceFullBtn').click()
    page.locator('#misoYesBtn' if pres['miso'] else '#misoNoBtn').click()
    assert snap(page)['rice']==pres['rice'] and snap(page)['miso']==pres['miso']
    box=page.locator('#serveDoneBtn').bounding_box();assert box and box['height']>=54;done('rice/miso controls are manual, visible and mobile-sized')

    ticket=snap(page)['ticket'];patient_id=snap(page)['patient']['id']
    page.locator('#serveDoneBtn').click();page.wait_for_function("()=>CKR11.snapshot().stage==='victory'",timeout=5000)
    expect(page.locator('#victoryArt')).to_be_visible();assert page.locator('#victoryArt').get_attribute('src').startswith('data:image/webp;base64,')
    page.wait_for_function("()=>victoryArt.complete&&victoryArt.naturalWidth>0")
    assert page.locator('.victory-native-copy strong').evaluate("el=>parseFloat(getComputedStyle(el).fontSize)")>=34
    page.screenshot(path=str(out/'desktop-victory-clear.png'))
    page.locator('#victoryContinueBtn').click();page.wait_for_function("()=>CKR11.snapshot().stage==='result'",timeout=5000)
    final=snap(page)['finalResult'];assert final and final['won'] and final['valid'] and snap(page)['won'] is True and snap(page)['ordersCompleted']==1 and snap(page)['streak']==1
    expected_total=round(final['prescriptionFidelity']*.25+final['cookingQuality']*.25+final['serviceFidelity']*.20+final['speedScore']*.15+final['patientMood']*.15)
    assert final['total']==expected_total
    invalid=page.evaluate("()=>CKR11.__qaScoreFinal({prescriptionFidelity:95,cookingQuality:90,serviceFidelity:100,speedScore:90,patientMood:90,gateBPass:false,servicePass:true})")
    assert invalid['total']>=90 and invalid['valid'] is False and invalid['rank']=='—'
    missing_base=page.evaluate("()=>CKR11.__qaScoreFinal({prescriptionFidelity:100,cookingQuality:100,serviceFidelity:100,speedScore:100,patientMood:100,gateBPass:true,servicePass:true,basePresent:false})")
    assert missing_base['total']==0 and missing_base['valid'] is False and missing_base['rank']=='—'
    assert snap(page)['serviceResult']['pass'] is True and page.locator('.score-card').count()==5
    expect(page.locator('.result-hero-r11.is-win')).to_be_visible();expect(page.locator('.result-rank')).to_be_visible();expect(page.locator('.result-detail-grid')).to_be_visible();assert page.locator('.cook-breakdown-chip').count()==5
    page.screenshot(path=str(out/'mobile-success-result.png'),full_page=True)
    page.set_viewport_size({'width':1536,'height':1024});page.wait_for_timeout(250)
    assert page.locator('#gameMain').evaluate("el=>el.classList.contains('is-result-mode')")
    assert page.locator('.result-shell').evaluate("el=>el.scrollHeight<=el.clientHeight+2")
    assert page.evaluate("()=>{const a=[...document.querySelectorAll('.result-shell .stage-actions button')];return a.length===2&&a.every(b=>{const r=b.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight-28&&r.width>0&&r.height>=40})}")
    page.screenshot(path=str(out/'desktop-result-one-screen.png'))
    done('RESULT fits 1536x1024 in one screen with both action buttons fully visible')
    for viewport in [{'width':1366,'height':768},{'width':810,'height':1080}]:
        page.set_viewport_size(viewport);page.wait_for_timeout(180)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
        for selector in ['#retryPatientBtn','#nextPatientBtn']:
            btn=page.locator(selector);btn.scroll_into_view_if_needed();box=btn.bounding_box();assert box and box['height']>=40 and box['width']>0
    page.set_viewport_size({'width':1536,'height':1024});page.wait_for_timeout(120)
    done('1366x768 and 810x1080 have no horizontal overflow and result actions remain reachable')

    assert page.evaluate("()=>CKR11.__qaShowRejected()") is True
    page.wait_for_function("()=>CKR11.snapshot().stage==='rejected-cutin'")
    expect(page.locator('.rejected-doctor')).to_be_visible();assert 'doctor_heat_bump.webp' in page.locator('.rejected-doctor').get_attribute('src')
    assert '被揍' in page.locator('.rejected-copy').inner_text() and 'ORDER REJECTED' in page.locator('.rejected-copy').inner_text()
    page.locator('#rejectedContinueBtn').click();wait_stage(page,'result')
    done('ORDER REJECTED plays doctor bump / hit cut-in before the result screen')

    page.locator('#nextPatientBtn').click();wait_stage(page,'consult')
    assert snap(page)['ticket']==ticket+1 and snap(page)['patient']['id']!=patient_id and snap(page)['doctor']=='heat'
    done('next patient advances ticket while keeping selected doctor for the shift')

    page.set_viewport_size({'width':1200,'height':900});page.goto(args.base_url,wait_until='networkidle');page.wait_for_function("()=>window.CKR11&&CKR11World.snapshot().ready")
    page.locator('#introSkipBtn').click();expect(page.locator('#introOverlay')).to_be_hidden()
    page.locator('[data-doctor="speed"]').click();wait_stage(page,'consult')
    review_order(page);page.locator('#consultConfirmBtn').click();wait_stage(page,'arcade')
    page.evaluate('CKR11.__qaSetIrritation(99.9)')
    page.wait_for_function("()=>CKR11.snapshot().cutInActive===true",timeout=5000);expect(page.locator('#eventOverlay')).to_be_visible()
    expect(page.locator('#eventKicker')).to_contain_text('90%');page.locator('#eventDismissBtn').click()
    page.wait_for_function("()=>CKR11.snapshot().stage==='fail-table-flip'",timeout=5000)
    expect(page.locator('.failure-table')).to_be_visible();src=page.locator('.failure-doctor').get_attribute('src');assert 'assets/r11/doctors/doctor_speed_bump.webp' in src,src
    page.screenshot(path=str(out/'desktop-timeout-failure.png'),full_page=True);done('patient timeout still triggers table flip with selected doctor reaction')
    page.locator('#retryPatientBtn').click();wait_stage(page,'consult')
    assert snap(page)['ticket']==1 and snap(page)['irritation']==0
    review_order(page)

    assert not errors,errors;assert not failed,failed;done('no uncaught JavaScript errors or failed runtime requests')
    rapid=browser.new_page(viewport={'width':390,'height':844},has_touch=True);rapid.set_default_timeout(20000)
    rapid.on('pageerror',lambda e:errors.append(str(e)))
    rapid.goto(args.base_url,wait_until='networkidle');rapid.wait_for_function("()=>window.CKR11&&CKR11World.snapshot().ready")
    rapid.wait_for_function("()=>introArt.src.startsWith('data:image/webp;base64,')",timeout=10000)
    expect(rapid.locator('#introArt')).to_be_visible();rapid.screenshot(path=str(out/'mobile-opening-cg.png'))
    rapid.locator('#introSkipBtn').click();expect(rapid.locator('#introOverlay')).to_be_hidden()
    assert rapid.locator('.mode-btn').count()==2 and rapid.evaluate("()=>CKR11.snapshot().mode")=='rapid'
    rapid.locator('[data-doctor="strategy"]').click();wait_stage(rapid,'consult')
    review_order(rapid);assert rapid.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
    rapid.screenshot(path=str(out/'mobile-consult-order.png'),full_page=True)
    meal_summary=' · '.join(rapid.locator('[data-note]').all_inner_texts())
    kitchen_amounts=read_amounts(rapid)
    rapid.locator('#consultConfirmBtn').click();wait_stage(rapid,'arcade')
    expect(rapid.locator('.rapid-order-card')).to_contain_text(meal_summary)
    assert rapid.locator('.rapid-lane').count()==7
    assert rapid.locator('.rapid-lane .rapid-food-name').count()==7
    assert rapid.locator('.rapid-lane .rapid-symptom-line').count()==7
    expect(rapid.locator('#pourTrayBtn')).to_be_disabled()
    tofu=rapid.locator('.measure-card[data-food="tofu"]')
    for value,count in [('0',0),('0.5',2),('1',4),('0.5',2),('0',0)]:
        tofu.locator(f'[data-portion="{value}"]').click()
        expect(tofu.locator('.measure-pile .food-piece')).to_have_count(count)
        rapid.wait_for_timeout(230)
        tofu.screenshot(path=str(out/f'measure-tofu-{count}.png'))
    assert rapid.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
    fill_rapid_order(rapid,kitchen_amounts)
    assert rapid.locator('.rapid-lane.is-touched').count()==7
    rapid.locator('#pourTrayBtn').click()
    touch=rapid.context.new_cdp_session(rapid)
    for dx,dy,cancel in [(0,-12,False),(50,-10,False),(0,45,False),(0,-60,True)]:
        swipe_pan(rapid,touch,dx,dy,cancel);assert snap(rapid)['rapidStirs']==0
    swipe_pan(rapid,touch,0,-90);assert snap(rapid)['rapidStirs']==1
    expect(rapid.locator('.toss-surface.in-flight')).to_have_count(1)
    rapid.locator('.toss-counter').screenshot(path=str(out/'mobile-wok.png'))
    expect(rapid.locator('button.toss-surface')).to_be_enabled()
    rapid.locator('button.toss-surface').press('Space');assert snap(rapid)['rapidStirs']==2
    rapid.locator('#rapidStirBtn').click();assert snap(rapid)['rapidStirs']==3
    done('zero, half and full change the food on the dish; touch swipes, Space and the button toss one pan at a time')
    expect(rapid.locator('#rapidServeBtn')).to_be_visible()
    old_ticket=snap(rapid)['ticket'];rapid.locator('#rapidServeBtn').click();rapid.wait_for_function("()=>CKR11.snapshot().stage==='rapid-reward'",timeout=5000)
    expect(rapid.locator('#rapidRewardArt')).to_be_visible();rapid.wait_for_function("()=>rapidRewardArt.src.startsWith('data:image/webp;base64,')&&rapidRewardArt.complete&&rapidRewardArt.naturalWidth>0",timeout=10000)
    expect(rapid.locator('#rapidRewardDoctor')).to_be_visible();expect(rapid.locator('#rapidRewardPatient')).to_be_visible()
    assert rapid.locator('#rapidRewardDoctor').get_attribute('src').endswith('.webp')
    assert rapid.locator('#rapidRewardPatient').get_attribute('src').endswith('.webp')
    assert snap(rapid)['ordersCompleted']==1 and snap(rapid)['streak']==1
    rapid.screenshot(path=str(out/'mobile-rapid-reward-cg.png'),full_page=True)
    rapid.locator('#rapidRewardContinueBtn').click();rapid.wait_for_function("(t)=>CKR11.snapshot().ticket===t+1",arg=old_ticket,timeout=5000)
    wait_stage(rapid,'consult');review_order(rapid)
    assert snap(rapid)['patient']['id']=='student' and snap(rapid)['streak']==1
    student_summary=' · '.join(rapid.locator('[data-note]').all_inner_texts())
    assert student_summary!=meal_summary
    rapid.locator('#consultConfirmBtn').click();wait_stage(rapid,'arcade')
    expect(rapid.locator('.rapid-order-card')).to_contain_text(student_summary)
    assert rapid.locator('.rapid-lane').count()==7 and rapid.locator('.rapid-lane.is-touched').count()==0
    done('Rapid Arcade shows the reward, interviews the next patient, and starts a fresh order')
    for lane in rapid.locator('.rapid-lane').all():lane.locator('[data-portion="0"]').click()
    expect(rapid.locator('#pourTrayBtn')).to_be_disabled()
    expect(rapid.locator('#pourTrayBtn')).to_contain_text('盤裡是空的')
    rapid.locator(portion_selector('tofu','1')).click()
    expect(rapid.locator('#pourTrayBtn')).to_be_enabled()
    rapid.locator(portion_selector('garlic','0.5')).click()
    rapid.locator('#pourTrayBtn').click()
    expect(rapid.locator('.pan-contents [data-food="tofu"]')).to_have_count(4)
    expect(rapid.locator('.pan-contents [data-food="garlic"]')).to_have_count(2)
    expect(rapid.locator('.pan-contents .food-piece')).to_have_count(6)
    for _ in range(3):rapid.locator('#rapidStirBtn').click()
    rapid.locator('#rapidServeBtn').click();wait_stage(rapid,'rejected-cutin')
    rapid.locator('#rejectedContinueBtn').click()
    assert not errors,errors
    rapid.locator('#retryPatientBtn').click();wait_stage(rapid,'consult')
    assert snap(rapid)['patient']['id']=='student' and snap(rapid)['ticket']==old_ticket+1
    review_order(rapid)
    done('a rejected rapid order can return to the same patient and retake the order')
    goal=snap(rapid)['rapidGoal']
    for ticket in range(old_ticket+1,goal+1):
        assert snap(rapid)['ticket']==ticket
        amounts=read_amounts(rapid)
        rapid.locator('#consultConfirmBtn').click()
        fill_rapid_order(rapid,amounts)
        rapid.locator('#pourTrayBtn').click()
        for _ in range(3):rapid.locator('#rapidStirBtn').click()
        rapid.locator('#rapidServeBtn').click()
        if ticket<goal:
            rapid.locator('#rapidRewardContinueBtn').click()
            review_order(rapid)
    rapid.locator('#victoryContinueBtn').click()
    expect(rapid.locator('.stage-head h1')).to_have_text(f'本班完成 {goal} 單')
    rapid.locator('#newShiftBtn').click()
    expect(rapid.locator('#introOverlay')).to_be_visible()
    assert snap(rapid)['ticket']==1 and not errors,errors
    done('all six patients can order from their visible tickets through a complete ten-order shift')
    rapid.close()

    still=browser.new_page(viewport={'width':360,'height':740},reduced_motion='reduce')
    still.goto(args.base_url,wait_until='networkidle')
    still.locator('#introSkipBtn').click()
    still.locator('[data-doctor="speed"]').click()
    expect(still.locator('#visitCut')).to_be_hidden()
    review_order(still)
    expect(still.locator('#statusBar')).to_be_hidden()
    expect(still.locator('#pressureHud')).to_be_hidden()
    still.locator('#consultConfirmBtn').click()
    wait_stage(still,'arcade')
    expect(still.locator('#visitCut')).to_be_hidden()
    done('reduced motion skips cutscenes and a 360px player can complete the interview')
    still.close()
    browser.close()
finally:
  (out/'report.json').write_text(json.dumps({'base_url':args.base_url,'checks':checks,'errors':errors,'failed_requests':failed},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
