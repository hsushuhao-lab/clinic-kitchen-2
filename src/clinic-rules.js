/* R8: Nicotine Dependence–Informed Clinical Gameplay.
   Three-layer model: Baseline dependence (FTND), Acute withdrawal symptoms, Meal prescription + cooking execution. */
(function(root){
  'use strict';
  // R8 patients: FTND baseline card + acute withdrawal symptom profile (0-4 scale)
  const patients = Object.freeze([
    {
      id: 'office',
      name: '上班族',
      sideQuestion: '你說胃口差，今天吃得下多少？',
      openingLine: '醫師，我戒菸第三天了。每到下午就很想抽菸，也吃不太下，晚上躺著又睡不著。',
      flavorAnswer: '照平常的辣度就好。蔥花先別撒，我今天聞到蔥味就吃不下。',
      sideAnswer: '我大概吃得下半碗飯。湯幫我留著，我想慢慢喝。',
      wish: '今天想吃正常辣，不要蔥，半碗飯就好，附熱味噌湯。',
      complaint: '工作壓力繁重，戒菸第三天，下午強烈菸癮難耐、煩躁不安，胃口差又難以入睡。',
      spicy: '正常',
      scallion: false,
      rice: '半碗飯',
      miso: true,
      ftnd: Object.freeze({ q1: 1, q2: 0, q3: 1, q4: 1, q5: 0, q6: 1, total: 4, severity: '中度依賴' }),
      clinicalStatus: Object.freeze({ craving: 3, irritability: 3, anxiety: 0, concentration: 0, restlessness: 0, appetite: 1, sleep: 3 })
    },
    {
      id: 'student',
      name: '大學生',
      sideQuestion: '忙著準備考試，今天有好好吃飯嗎？',
      openingLine: '醫師，最近準備期末考，書看了好幾頁都沒讀進去。戒菸以後，連一點小事都會讓我心煩。',
      flavorAnswer: '等一下還要去圖書館，正常辣就好。蔥花可以加，我喜歡那個香味。',
      sideAnswer: '早上趕考試只吃了兩口，飯給我一整碗吧，也想喝碗味噌湯。',
      wish: '想吃正常辣、加蔥花，配一整碗飯，要味噌湯。',
      complaint: '準備期末考熬夜念書，戒菸後注意力渙散又煩躁，熬夜後食慾差睡不好，急需安撫。',
      spicy: '正常',
      scallion: true,
      rice: '正常飯',
      miso: true,
      ftnd: Object.freeze({ q1: 2, q2: 1, q3: 1, q4: 1, q5: 0, q6: 1, total: 6, severity: '中度依賴' }),
      clinicalStatus: Object.freeze({ craving: 3, irritability: 3, anxiety: 0, concentration: 3, restlessness: 0, appetite: 3, sleep: 3 })
    },
    {
      id: 'driver',
      name: '司機',
      sideQuestion: '跑了一天的車，現在胃口怎麼樣？',
      openingLine: '我開一整天的車，以前停車就想點菸。現在忍住了，等紅燈的時候卻煩得坐不住。',
      flavorAnswer: '開車跑了一整天，今晚想吃重辣。蔥花幫我撒下去，這樣最對味。',
      sideAnswer: '一整碗飯才夠。湯就免了，我等一下又要上路。',
      wish: '給我重辣、蔥花多香一點，飯要正常份量，不要湯。',
      complaint: '整天市區開車精神高度緊繃，戒菸後菸癮衝動特別難耐，情緒暴躁、坐立難安。',
      spicy: '重辣',
      scallion: true,
      rice: '正常飯',
      miso: false,
      ftnd: Object.freeze({ q1: 2, q2: 1, q3: 2, q4: 1, q5: 1, q6: 1, total: 8, severity: '重度依賴' }),
      clinicalStatus: Object.freeze({ craving: 4, irritability: 4, anxiety: 4, concentration: 3, restlessness: 4, appetite: 3, sleep: 0 })
    },
    {
      id: 'auntie',
      name: '阿姨',
      sideQuestion: '妳說想吃點熱的，要留些胃口喝湯嗎？',
      openingLine: '醫師啊，我這幾天心裡老是掛著事，晚上翻來翻去睡不好。今天想吃點熱的。',
      flavorAnswer: '照平常的辣度就好了，起鍋時撒點蔥花，吃起來特別香。',
      sideAnswer: '飯盛半碗就好，留點胃口給湯。天涼，我想捧著湯碗暖暖手。',
      wish: '正常辣、要蔥花，今天飯只要半碗，要一碗味噌湯。',
      complaint: '最近心神不寧、戒菸後焦慮加重，入夜難以入眠，心情鬱悶時總想找熱食舒緩。',
      spicy: '正常',
      scallion: true,
      rice: '半碗飯',
      miso: true,
      ftnd: Object.freeze({ q1: 1, q2: 0, q3: 1, q4: 0, q5: 0, q6: 1, total: 3, severity: '輕度依賴' }),
      clinicalStatus: Object.freeze({ craving: 3, irritability: 3, anxiety: 0, concentration: 3, restlessness: 0, appetite: 2, sleep: 4 })
    },
    {
      id: 'quiet',
      name: '安靜的訪客',
      sideQuestion: '我們慢慢來。飯和湯想怎麼配？',
      openingLine: '戒菸以後嘴裡總覺得空空的，做事也容易分心。我想坐下來，安安靜靜吃頓飯。',
      flavorAnswer: '平常的辣度就好。可以不要撒蔥嗎？我偏好簡單一點。',
      sideAnswer: '飯還是盛一整碗吧，我可以慢慢吃。今天不想喝湯，謝謝。',
      wish: '我想吃正常辣，不要蔥，飯要一碗，不要味噌湯。',
      complaint: '胸口堵著悶悶的，戒菸後嘴裡空空的，食慾減退又難以集中精神，只想靜靜吃一頓。',
      spicy: '正常',
      scallion: false,
      rice: '正常飯',
      miso: false,
      ftnd: Object.freeze({ q1: 1, q2: 0, q3: 1, q4: 1, q5: 0, q6: 0, total: 3, severity: '輕度依賴' }),
      clinicalStatus: Object.freeze({ craving: 3, irritability: 3, anxiety: 0, concentration: 0, restlessness: 0, appetite: 3, sleep: 1 })
    },
    {
      id: 'repeat',
      name: '熟客',
      sideQuestion: '換工作後，飯量還跟以前一樣嗎？',
      openingLine: '醫師，我又來了。換工作以後事情一多，我就容易煩，今天也一直想抽菸。',
      flavorAnswer: '這次想換重辣！不過跟上次一樣，拜託不要放蔥。',
      sideAnswer: '老樣子，半碗飯，還要一碗熱湯。喝完湯我才覺得這頓吃完了。',
      wish: '這次試試重辣，不放蔥，再配半碗飯，附熱味噌湯。',
      complaint: '剛換新工作適應不良，戒菸後焦慮暴躁雙重夾擊、衝動難耐，渴望重辣麻婆豆腐壓壓驚。',
      spicy: '重辣',
      scallion: false,
      rice: '半碗飯',
      miso: true,
      ftnd: Object.freeze({ q1: 2, q2: 1, q3: 2, q4: 1, q5: 1, q6: 2, total: 9, severity: '重度依賴' }),
      clinicalStatus: Object.freeze({ craving: 4, irritability: 4, anxiety: 4, concentration: 0, restlessness: 4, appetite: 1, sleep: 3 })
    }
  ]);

  // R6 Consolidated Stations: Consult (X: -10.5), Prep (X: 5.0), Wok (X: 9.0), Serve (X: 11.5)
  const stations = Object.freeze([
    {id:'consult',name:'診間',label:'01 診間問診開單',x:-10.5,z:-1.4,at:[-10.5,-.65],r:1.8},
    {id:'prep',name:'備料檯',label:'02 取材備料',x:5,z:-2.2,at:[5,-1.4],r:1.6},
    {id:'wok',name:'炒鍋爐台',label:'03 炒鍋收汁',x:9,z:-2.2,at:[9,-1.35],r:1.6},
    {id:'serve',name:'配餐檯',label:'04 配飯味噌湯',x:11.5,z:-2.2,at:[11.5,-1.35],r:1.6}
  ]);

  // R8 ingredients: tofu and pork are FIXED at 1 (no portion selection)
  // Adjustable: douban→Craving, garlic→Irritability, chili→Restlessness, pepper→Anxiety, scallion→Concentration
  const INGREDIENTS = Object.freeze({
    tofu:    { id: 'tofu',    name: '豆腐',   key: '1', defaultPortion: 1, fixed: true },
    pork:    { id: 'pork',   name: '絞肉',   key: '2', defaultPortion: 1, fixed: true },
    douban:  { id: 'douban', name: '豆瓣醬', key: '3', defaultPortion: 1, fixed: false, targets: 'craving' },
    garlic:  { id: 'garlic', name: '蒜',     key: '4', defaultPortion: 1, fixed: false, targets: 'irritability' },
    scallion:{ id: 'scallion',name: '青蔥',  key: '5', defaultPortion: 1, fixed: false, targets: 'concentration' },
    chili:   { id: 'chili',  name: '辣椒',   key: '6', defaultPortion: 0, fixed: false, targets: 'restlessness' },
    pepper:  { id: 'pepper', name: '花椒',   key: '7', defaultPortion: 0, fixed: false, targets: 'anxiety' }
  });

  const VALID_PORTIONS = Object.freeze([0, 0.5, 1]);
  function isValidPortion(p) { return VALID_PORTIONS.includes(p); }

  // R8 symptom → expected portion mapping per spec 5.4:
  // symptom = 0 → 0 份
  // symptom = 1 or 2 → 0.5 份
  // symptom = 3 or 4 → 1 份
  function symptomToTargetPortion(symptomValue) {
    const v = Number(symptomValue) || 0;
    if (v === 0) return 0;
    if (v <= 2) return 0.5;
    return 1;
  }

  // Build expected portions for a patient's adjustable ingredients
  function buildExpectedPortions(patient) {
    const s = patient.clinicalStatus;
    return {
      douban:   symptomToTargetPortion(s.craving),
      garlic:   symptomToTargetPortion(s.irritability),
      chili:    symptomToTargetPortion(s.restlessness),
      pepper:   symptomToTargetPortion(s.anxiety),
      scallion: symptomToTargetPortion(s.concentration),
      tofu: 1,
      pork: 1
    };
  }

  // R11/M5 uses a visible 0–100 symptom score on every ingredient card.
  // 0–40 => 0 portion; 41–70 => half; 71–100 => full.
  const R11_SYMPTOM_TARGETS = Object.freeze({
    tofu:'sleep',
    pork:'appetite',
    douban:'craving',
    garlic:'irritability',
    scallion:'concentration',
    chili:'restlessness',
    pepper:'anxiety'
  });

  function symptomSeverity100(value) {
    return Math.max(0, Math.min(100, Math.round((Number(value) || 0) * 25)));
  }

  function severity100ToPortion(score) {
    const v = Math.max(0, Math.min(100, Number(score) || 0));
    if (v <= 40) return 0;
    if (v <= 70) return 0.5;
    return 1;
  }

  function buildR11ExpectedPortions(patient) {
    const status = patient && patient.clinicalStatus || {};
    const portions = Object.fromEntries(Object.entries(R11_SYMPTOM_TARGETS).map(([id,key]) => [
      id, severity100ToPortion(symptomSeverity100(status[key]))
    ]));
    portions.tofu = 1;
    portions.pork = 1;
    return portions;
  }

  function buildClinicalPrescription(patient) {
    const s = patient.clinicalStatus || {};
    const portions = buildExpectedPortions(patient);

    return Object.freeze({
      patientId: patient.id,
      portions: Object.freeze({ ...portions }),

      // Appetite 0-2 => half bowl; 3-4 => full bowl.
      rice: Number(s.appetite || 0) >= 3
        ? '\u6b63\u5e38\u98ef'
        : '\u534a\u7897\u98ef',

      // Sleep disturbance 0-1 => no soup; 2-4 => miso.
      miso: Number(s.sleep || 0) >= 2,

      targets: Object.freeze({
        douban: 'Craving',
        garlic: 'Irritability',
        pepper: 'Anxiety',
        scallion: 'Concentration',
        chili: 'Restlessness',
        rice: 'Appetite',
        miso: 'Sleep'
      })
    });
  }

  function buildR11ClinicalPrescription(patient) {
    const s = patient.clinicalStatus || {};
    const portions = buildR11ExpectedPortions(patient);
    return Object.freeze({
      patientId: patient.id,
      portions: Object.freeze({ ...portions }),
      rice: Number(s.appetite || 0) >= 3 ? '\u6b63\u5e38\u98ef' : '\u534a\u7897\u98ef',
      miso: Number(s.sleep || 0) >= 2,
      targets: Object.freeze({
        tofu:'Sleep',
        pork:'Appetite',
        douban:'Craving',
        garlic:'Irritability',
        scallion:'Concentration',
        chili:'Restlessness',
        pepper:'Anxiety',
        rice:'Appetite',
        miso:'Sleep'
      })
    });
  }

  function createWok() {
    return {
      hasFood: false,
      contents: { tofu: 0, pork: 0, douban: 0, garlic: 0, scallion: 0, pepper: 0, chili: 0 },
      stirs: 0,
      flame: 'off', // 'off' | 'low' | 'high'
      highHeatSeconds: 0,
      lowHeatSeconds: 0,
      eqSimmerTime: 0,
      isSimmered: false,
      isBurnt: false,
      overheatSeconds: 0
    };
  }

  function addBatchToWok(wok, preparedTray) {
    if (wok.hasFood) {
      throw new Error('Wok already contains food');
    }
    let count = 0;
    for (const [id, portion] of Object.entries(preparedTray)) {
      if (portion > 0) {
        wok.contents[id] = portion;
        count += portion;
      }
    }
    if (count === 0) {
      throw new Error('Cannot add empty tray to wok');
    }
    wok.hasFood = true;
    return wok;
  }

  function equivalentSimmerTime(highSeconds = 0, lowSeconds = 0) {
    return Number((Math.max(0, highSeconds) + 0.5 * Math.max(0, lowSeconds)).toFixed(4));
  }

  function heatPenaltyR6(eqSeconds = 0, isBurnt = false) {
    if (isBurnt) return 20;
    if (eqSeconds <= 4.0) return 0;
    const excess = Math.max(0, eqSeconds - 4.0);
    return Math.min(20, Math.floor(excess + 1e-7));
  }

  // Legacy heat penalty function for backwards compatibility
  function heatPenalty(seconds = 0, burnt = false) {
    return Math.max(burnt ? 20 : 0, Math.min(20, Math.floor(Math.max(0, seconds) + 1e-7)));
  }

  // R8 evaluation function: stricter prescription mapping and Gate B
  function evaluateR8(order, dish, patient) {
    const contents = dish.contents || {};
    const eqSimmer = dish.eqSimmerTime !== undefined ? dish.eqSimmerTime : equivalentSimmerTime(dish.highHeatSeconds || 0, dish.lowHeatSeconds || 0);
    const heatPen = heatPenaltyR6(eqSimmer, dish.isBurnt);
    const stirs = dish.stirs || 0;
    const rice = dish.rice || dish.ricePortion || '未盛飯';
    const miso = dish.miso !== undefined ? dish.miso : false;

    let score = 100;
    const checks = [];

    // R8: tofu and pork are fixed at 1 — penalize if missing or < 1
    const tofuOk = (contents.tofu || 0) >= 1;
    const porkOk = (contents.pork || 0) >= 1;
    if (!tofuOk || !porkOk) {
      const pen = (!tofuOk ? 20 : 0) + (!porkOk ? 20 : 0);
      score -= pen;
      const missing = [!tofuOk && '豆腐', !porkOk && '絞肉'].filter(Boolean).join('、');
      checks.push({ label: '基底食材', expected: '豆腐+絞肉各1份', actual: `缺 ${missing}`, ok: false, penalty: pen });
    } else {
      checks.push({ label: '基底食材', expected: '豆腐+絞肉各1份', actual: '齊備', ok: true, penalty: 0 });
    }

    // Check if this is a Rush ticket (night shift) where ticket requirements define the prescription
    const isRush = (order && order.target !== undefined) || (typeof window !== 'undefined' && window.CKRush && window.CKRush.snapshot && window.CKRush.snapshot().mode === 'rush');

    // R8 prescription fidelity: adjustable ingredients must match symptom→portion mapping
    const prescription = (patient && !isRush)
      ? buildClinicalPrescription(patient)
      : {
          portions: {
            douban: 1,
            garlic: 1,
            scallion: order && order.scallion ? 1 : 0,
            pepper: order && order.spicy === '\u91cd\u8fa3' ? 1 : 0,
            chili: 0,
            tofu: 1,
            pork: 1
          },
          rice: (order && order.rice) || '\u6b63\u5e38\u98ef',
          miso: !!(order && order.miso)
        };

    const expected = prescription.portions;
    const adjustable = ['douban', 'garlic', 'scallion', 'chili', 'pepper'];
    const labelMap = { douban: '豆瓣醬→Craving', garlic: '蒜→Irritability', scallion: '蔥→Concentration', chili: '辣椒→Restlessness', pepper: '花椒→Anxiety' };
    let totalPrescriptionPenalty = 0;

    for (const ing of adjustable) {
      const actual = contents[ing] || 0;
      const exp = expected[ing];
      const diff = Math.abs(actual - exp);
      let pen = 0;
      if (diff >= 1.0) pen = 25;
      else if (diff >= 0.5) pen = 12;
      if (pen > 0) {
        score -= pen;
        totalPrescriptionPenalty += pen;
        checks.push({ label: labelMap[ing], expected: `${exp === 0 ? '0份' : exp === 0.5 ? '半份' : '1份'}`, actual: `${actual === 0 ? '0份' : actual === 0.5 ? '半份' : '1份'}`, ok: false, penalty: pen });
      } else {
        checks.push({ label: labelMap[ing], expected: `${exp === 0 ? '0份' : exp === 0.5 ? '半份' : '1份'}`, actual: `${actual === 0 ? '0份' : actual === 0.5 ? '半份' : '1份'}`, ok: true, penalty: 0 });
      }
    }

    // Prescription fidelity gate: max possible penalty from 5 ingredients is 125; 
    // fidelity score = (125 - totalPrescriptionPenalty) / 125 * 100
    const prescriptionFidelity = Math.max(0, Math.round((125 - totalPrescriptionPenalty) / 125 * 100));
    const gateB_pass = prescriptionFidelity >= 70;

    // 3. Stirring technique (20 points)
    if (stirs < 3) {
      const pen = (3 - stirs) * 7;
      score -= pen;
      checks.push({ label: '翻炒手法', expected: '推翻勻炒3次', actual: `翻炒 ${stirs} 次`, ok: false, penalty: pen });
    } else {
      checks.push({ label: '翻炒手法', expected: '推翻勻炒3次', actual: `翻炒 ${stirs} 次`, ok: true, penalty: 0 });
    }

    // 4. Flame & Simmering Reduction
    if (eqSimmer < 3.5) {
      const pen = Math.min(20, Math.round((4.0 - eqSimmer) * 5));
      score -= pen;
      checks.push({ label: '收汁火候', expected: '4等效秒濃郁收汁', actual: `收汁不足 (${eqSimmer.toFixed(1)}s)`, ok: false, penalty: pen });
    } else if (heatPen > 0) {
      score -= heatPen;
      checks.push({ label: '收汁火候', expected: '4等效秒收汁後關火', actual: `逾時 ${(eqSimmer - 4).toFixed(1)}s (-${heatPen}%)`, ok: false, penalty: heatPen });
    } else {
      checks.push({ label: '收汁火候', expected: '4等效秒濃郁收汁', actual: '火候極佳', ok: true, penalty: 0 });
    }

    // 5. Rice portion — R8 penalty: 25 for mismatch
    const expectedRice = prescription.rice;
    if (rice !== expectedRice) {
      score -= 25;
      checks.push({ label: '配飯份量', expected: expectedRice, actual: rice, ok: false, penalty: 25 });
    } else {
      checks.push({ label: '配飯份量', expected: expectedRice, actual: rice, ok: true, penalty: 0 });
    }

    // 6. Miso soup — R8 penalty: 18 for mismatch
    const expectedMiso = prescription.miso;
    if (miso !== expectedMiso) {
      score -= 18;
      checks.push({ label: '味噌湯', expected: expectedMiso ? '要附湯' : '不要湯', actual: miso ? '有湯' : '無湯', ok: false, penalty: 18 });
    } else {
      checks.push({ label: '味噌湯', expected: expectedMiso ? '要附湯' : '不要湯', actual: miso ? '有湯' : '無湯', ok: true, penalty: 0 });
    }

    const finalQuality = Math.max(0, Math.min(100, score));

    // Hard fail conditions: Gate B (prescription fidelity < 70)
    const hardFail = !gateB_pass;
    const hardFailReason = hardFail ? `處方符合度 ${prescriptionFidelity}% < 70%（Gate B 未通過）` : null;

    return { quality: finalQuality, checks, prescriptionFidelity, gateB_pass, hardFail, hardFailReason };
  }

  // R6 evaluator kept for backwards compatibility
  function evaluateR6(order, dish) {
    const contents = dish.contents || {};
    const eqSimmer = dish.eqSimmerTime !== undefined ? dish.eqSimmerTime : equivalentSimmerTime(dish.highHeatSeconds || 0, dish.lowHeatSeconds || 0);
    const heatPen = heatPenaltyR6(eqSimmer, dish.isBurnt);
    const stirs = dish.stirs || 0;
    const rice = dish.rice || dish.ricePortion || '未盛飯';
    const miso = dish.miso !== undefined ? dish.miso : false;

    let score = 100;
    const checks = [];

    const core = ['tofu', 'pork', 'douban', 'garlic'];
    const missingCore = core.filter(id => !contents[id] || contents[id] <= 0);
    if (missingCore.length > 0) {
      const pen = Math.min(40, missingCore.length * 10);
      score -= pen;
      checks.push({ label: '必備食材', expected: '齊全4項', actual: `缺 ${missingCore.length} 項`, ok: false, penalty: pen });
    } else {
      checks.push({ label: '必備食材', expected: '齊全4項', actual: '齊備', ok: true, penalty: 0 });
    }

    const hasScallion = (contents.scallion || 0) > 0;
    const expectedScallion = !!order.scallion;
    if (hasScallion !== expectedScallion) {
      const pen = expectedScallion ? 8 : 10;
      score -= pen;
      checks.push({ label: '蔥花偏好', expected: expectedScallion ? '要蔥' : '不要蔥', actual: hasScallion ? '有蔥' : '無蔥', ok: false, penalty: pen });
    } else {
      checks.push({ label: '蔥花偏好', expected: expectedScallion ? '要蔥' : '不要蔥', actual: hasScallion ? '有蔥' : '無蔥', ok: true, penalty: 0 });
    }

    const hasPepper = (contents.pepper || 0) > 0;
    const expectedHeavy = order.spicy === '重辣';
    if (hasPepper !== expectedHeavy) {
      const pen = 7;
      score -= pen;
      checks.push({ label: '辣度調味', expected: order.spicy, actual: hasPepper ? '重辣' : '正常', ok: false, penalty: pen });
    } else {
      checks.push({ label: '辣度調味', expected: order.spicy, actual: hasPepper ? '重辣' : '正常', ok: true, penalty: 0 });
    }

    if (stirs < 3) {
      const pen = (3 - stirs) * 8;
      score -= pen;
      checks.push({ label: '翻炒手法', expected: '推翻勻炒3次', actual: `翻炒 ${stirs} 次`, ok: false, penalty: pen });
    } else {
      checks.push({ label: '翻炒手法', expected: '推翻勻炒3次', actual: `翻炒 ${stirs} 次`, ok: true, penalty: 0 });
    }

    if (eqSimmer < 3.5) {
      const pen = Math.min(20, Math.round((4.0 - eqSimmer) * 5));
      score -= pen;
      checks.push({ label: '收汁火候', expected: '4等效秒濃郁收汁', actual: `收汁不足 (${eqSimmer.toFixed(1)}s)`, ok: false, penalty: pen });
    } else if (heatPen > 0) {
      score -= heatPen;
      checks.push({ label: '收汁火候', expected: '4等效秒收汁後關火', actual: `逾時 ${(eqSimmer - 4).toFixed(1)}s (-${heatPen}%)`, ok: false, penalty: heatPen });
    } else {
      checks.push({ label: '收汁火候', expected: '4等效秒濃郁收汁', actual: '火候極佳', ok: true, penalty: 0 });
    }

    const expectedRice = order.rice || '正常飯';
    if (rice !== expectedRice) {
      score -= 5;
      checks.push({ label: '配飯份量', expected: expectedRice, actual: rice, ok: false, penalty: 5 });
    } else {
      checks.push({ label: '配飯份量', expected: expectedRice, actual: rice, ok: true, penalty: 0 });
    }

    const expectedMiso = !!order.miso;
    if (miso !== expectedMiso) {
      score -= 5;
      checks.push({ label: '味噌湯', expected: expectedMiso ? '要附湯' : '不要湯', actual: miso ? '有湯' : '無湯', ok: false, penalty: 5 });
    } else {
      checks.push({ label: '味噌湯', expected: expectedMiso ? '要附湯' : '不要湯', actual: miso ? '有湯' : '無湯', ok: true, penalty: 0 });
    }

    const finalQuality = Math.max(0, Math.min(100, score));
    return { quality: finalQuality, checks };
  }

  function calculateMealOutcome({ beforeCraving, afterCraving, metricMode = 'relative' }) {
    if (beforeCraving <= 0) {
      return {
        beforeCraving: 0,
        afterCraving: 0,
        relativeReduction: 0,
        absoluteReduction: 0,
        success: true,
        reason: '已平靜，降幅不適用'
      };
    }
    const rel = (beforeCraving - afterCraving) / beforeCraving;
    const abs = beforeCraving - afterCraving;
    const success = metricMode === 'absolute' ? (abs >= 25) : (rel >= 0.25 - 1e-9);
    return {
      beforeCraving,
      afterCraving,
      relativeReduction: Number(rel.toFixed(6)),
      absoluteReduction: Number(abs.toFixed(2)),
      success,
      reason: success ? '達到舒壓門檻（降幅 ≥25%）' : '未達舒壓門檻（降幅 <25%）'
    };
  }

  // R8 calculateClinicalMetrics: operates on 0-4 withdrawal symptom scale
  // FTND is immutable — never modified here
  function calculateClinicalMetrics(beforeMetrics, quality, checks = [], order = {}, dish = {}) {
    const defaultMetrics = { craving: 3, irritability: 2, anxiety: 2, concentration: 2, restlessness: 2, appetite: 2, sleep: 2 };
    const b = beforeMetrics || defaultMetrics;
    const qRatio = Math.max(0, Math.min(100, Number(quality) || 0)) / 100;

    // Primary: Craving on 0-4 scale; success = 25% relative reduction
    const cBefore = Math.max(0, Number(b.craving) || 0);
    // R8: craving mapped to 0-4; reduction proportional to quality
    const cAfter = Math.max(0, Number((cBefore * (1 - 0.5 * qRatio)).toFixed(2)));
    const cReduction = cBefore > 0 ? (cBefore - cAfter) / cBefore : 0;
    const won = cReduction >= 0.25 - 1e-9;

    // Secondary withdrawal symptoms (0-4 scale, lower is better for most)
    const irritBefore = Math.max(0, Number(b.irritability) || 0);
    const irritDrop = won ? Number((irritBefore * 0.4 * qRatio).toFixed(2)) : Number((irritBefore * 0.1 * qRatio).toFixed(2));
    const irritAfter = Math.max(0, irritBefore - irritDrop);

    const anxBefore = Math.max(0, Number(b.anxiety) || 0);
    const anxDrop = won ? Number((anxBefore * 0.4 * qRatio).toFixed(2)) : Number((anxBefore * 0.1 * qRatio).toFixed(2));
    const anxAfter = Math.max(0, anxBefore - anxDrop);

    const concBefore = Math.max(0, Number(b.concentration) || 0);
    // concentration difficulty = higher is worse; cooking helps reduce it
    const concDrop = won ? Number((concBefore * 0.35 * qRatio).toFixed(2)) : Number((concBefore * 0.08 * qRatio).toFixed(2));
    const concAfter = Math.max(0, concBefore - concDrop);

    const restBefore = Math.max(0, Number(b.restlessness) || 0);
    const restDrop = won ? Number((restBefore * 0.4 * qRatio).toFixed(2)) : Number((restBefore * 0.08 * qRatio).toFixed(2));
    const restAfter = Math.max(0, restBefore - restDrop);

    const appBefore = Math.max(0, Number(b.appetite) || 0);
    // appetite difficulty = higher means lower appetite; good meal improves appetite
    const appDrop = won ? Number((appBefore * 0.35 * qRatio).toFixed(2)) : Number((appBefore * 0.05 * qRatio).toFixed(2));
    const appAfter = Math.max(0, appBefore - appDrop);

    const sleepBefore = Math.max(0, Number(b.sleep) || 0);
    const sleepDrop = won ? Number((sleepBefore * 0.3 * qRatio).toFixed(2)) : Number((sleepBefore * 0.05 * qRatio).toFixed(2));
    const sleepAfter = Math.max(0, sleepBefore - sleepDrop);

    const afterMetrics = {
      craving: Number(cAfter.toFixed(2)),
      irritability: Number(irritAfter.toFixed(2)),
      anxiety: Number(anxAfter.toFixed(2)),
      concentration: Number(concAfter.toFixed(2)),
      restlessness: Number(restAfter.toFixed(2)),
      appetite: Number(appAfter.toFixed(2)),
      sleep: Number(sleepAfter.toFixed(2))
    };

    const deltaMetrics = {
      craving:       Number((afterMetrics.craving - cBefore).toFixed(2)),
      irritability:  Number((afterMetrics.irritability - irritBefore).toFixed(2)),
      anxiety:       Number((afterMetrics.anxiety - anxBefore).toFixed(2)),
      concentration: Number((afterMetrics.concentration - concBefore).toFixed(2)),
      restlessness:  Number((afterMetrics.restlessness - restBefore).toFixed(2)),
      appetite:      Number((afterMetrics.appetite - appBefore).toFixed(2)),
      sleep:         Number((afterMetrics.sleep - sleepBefore).toFixed(2))
    };

    const comfortScore = Math.max(0, Math.min(100, Math.round(
      40 * qRatio +
      15 * (won ? 1 : 0.3) +
      20 * (1 - cAfter / Math.max(1, cBefore)) +
      15 * (1 - irritAfter / Math.max(1, irritBefore)) +
      10 * (1 - anxAfter / Math.max(1, anxBefore))
    )));

    const metrics = {
      craving:       { before: cBefore,      after: afterMetrics.craving,       delta: deltaMetrics.craving },
      irritability:  { before: irritBefore,  after: afterMetrics.irritability,  delta: deltaMetrics.irritability },
      anxiety:       { before: anxBefore,    after: afterMetrics.anxiety,       delta: deltaMetrics.anxiety },
      concentration: { before: concBefore,   after: afterMetrics.concentration, delta: deltaMetrics.concentration },
      restlessness:  { before: restBefore,   after: afterMetrics.restlessness,  delta: deltaMetrics.restlessness },
      appetite:      { before: appBefore,    after: afterMetrics.appetite,      delta: deltaMetrics.appetite },
      sleep:         { before: sleepBefore,  after: afterMetrics.sleep,         delta: deltaMetrics.sleep }
    };

    return {
      before: b,
      after: afterMetrics,
      delta: deltaMetrics,
      metrics,
      cravingBefore: cBefore,
      cravingAfter: afterMetrics.craving,
      relativeReduction: Number(cReduction.toFixed(6)),
      success: won,
      comfortScore
    };
  }

  // R8 patient review: withdrawal-focused language
  function generatePatientReview(patient, quality, checks = [], dish = {}, won = true) {
    const riceOk = checks.some(c => c.label.includes('飯') && c.ok);
    const misoOk = checks.some(c => c.label.includes('味噌') && c.ok);
    const prescOk = checks.filter(c => ['豆瓣醬→Craving','蒜→Irritability','辣椒→Restlessness','花椒→Anxiety','蔥→Concentration'].includes(c.label)).every(c => c.ok);

    const cravingRelief = won
      ? (prescOk ? '吃了這碗飯，嘴裡對菸的渴望平靜下來了。' : '菸癮還在，但吃完肚子有點安慰。')
      : '吃完胸口還是堵著，菸癮根本沒有緩解。';

    const irritabilityRelief = won
      ? '緊繃的情緒舒緩許多，煩躁感明顯減輕了。'
      : '心情更煩躁了，感覺什麼都不對。';

    const comfortText = won
      ? `熱騰騰的麻婆豆腐下肚，${riceOk ? '配著剛好的米飯，' : ''}整個人放鬆了。`
      : '吃完還是坐立難安，完全沒有被舒緩的感覺。';

    const tasteAcceptance = prescOk
      ? '口味調配剛剛好，吃得很順口，剛好符合今天的需求。'
      : '調味有些偏差，和我想要的口感有落差。';

    const quote = won
      ? `「這正是我需要的！${cravingRelief}謝謝你的用心調配！」`
      : `「這根本不對我的症狀！${cravingRelief}下次請按照症狀來調味！」`;

    return {
      numbing: cravingRelief,
      comfort: comfortText,
      satiety: tasteAcceptance,
      mental: irritabilityRelief,
      quote
    };
  }

  // Legacy evaluate function for backwards compatibility with R5 tests
  function evaluate(order, dish) {
    const heat = heatPenalty(dish.overheatSeconds, dish.isBurnt);
    const actual = {
      spicy: dish.hasPepper && dish.hasDouban ? '重辣' : dish.hasDouban ? '正常' : '微辣',
      scallion: !!dish.hasScallion,
      rice: dish.ricePortion
    };
    const checks = [
      { label: '辣度', expected: order.spicy, actual: actual.spicy, ok: actual.spicy === order.spicy, penalty: 10 },
      { label: '蔥花', expected: order.scallion ? '要蔥' : '不要蔥', actual: actual.scallion ? '有蔥' : '無蔥', ok: actual.scallion === order.scallion, penalty: order.scallion ? 10 : 15 },
      { label: '飯量', expected: order.rice, actual: actual.rice, ok: actual.rice === order.rice, penalty: actual.rice === '未盛飯' ? 15 : 5 },
      { label: '火候', expected: '4秒收汁後關火', actual: !dish.isSimmered ? '未收汁' : heat ? `大火逾時 ${(dish.overheatSeconds || 0).toFixed(1)}秒${dish.isBurnt ? '／焦鍋' : ''}` : '收汁完成', ok: dish.isSimmered && heat === 0, penalty: dish.isSimmered ? heat : 15 }
    ];
    return { quality: Math.max(50, 100 - checks.reduce((n, c) => n + (c.ok ? 0 : c.penalty), 0)), checks, actual };
  }


  // R11 keeps the legacy R8 ingredient contract intact while exposing a fully adjustable gameplay contract.
  const R11_INGREDIENTS = Object.freeze(Object.fromEntries(
    Object.entries(INGREDIENTS).map(([id, meta]) => [id, Object.freeze({ ...meta, fixed: false })])
  ));

  function evaluateR11Portions(portions, patient, options = {}) {
    const expected = buildR11ExpectedPortions(patient);
    const doctor = options && options.doctor ? String(options.doctor) : '';
    const labelMap = {
      tofu:'豆腐→Craving', pork:'絞肉→Appetite', douban:'豆瓣醬→Craving', garlic:'蒜→Irritability',
      scallion:'蔥→Concentration', chili:'辣椒→Restlessness', pepper:'花椒→Anxiety'
    };
    const tofuPresent = Number(portions && portions.tofu || 0) > 0;
    const porkPresent = Number(portions && portions.pork || 0) > 0;
    const missingBase = !tofuPresent || !porkPresent;
    let penalty = 0;
    const checks = Object.keys(R11_INGREDIENTS).map(id => {
      const target = Number(expected[id] || 0);
      const actual = Number(portions && portions[id] || 0);
      const diff = Math.abs(actual - target);
      const itemPenalty = diff >= 1 ? (doctor === 'strategy' ? 12 : 15) : diff >= 0.5 ? (doctor === 'strategy' ? 3 : 7) : 0;
      penalty += itemPenalty;
      return { id, name: labelMap[id], target, actual, diff, penalty: itemPenalty, ok: itemPenalty === 0 };
    });
    const fidelity = missingBase ? 0 : Math.max(0, 100 - penalty);
    return {
      expected,
      fidelity,
      gateB_pass: !missingBase && fidelity >= 70,
      checks,
      missingBase,
      basePresent: !missingBase,
      modifier: doctor === 'strategy' ? 'strategy' : null
    };
  }

  root.CKClinicRules = {
    patients,
    stations,
    INGREDIENTS,
    R11_INGREDIENTS,
    VALID_PORTIONS,
    isValidPortion,
    symptomToTargetPortion,
    buildExpectedPortions,
    buildClinicalPrescription,
    R11_SYMPTOM_TARGETS,
    symptomSeverity100,
    severity100ToPortion,
    buildR11ExpectedPortions,
    buildR11ClinicalPrescription,
    createWok,
    addBatchToWok,
    equivalentSimmerTime,
    heatPenaltyR6,
    evaluateR6,
    evaluateR8,
    evaluateR11Portions,
    calculateMealOutcome,
    calculateClinicalMetrics,
    generatePatientReview,
    heatPenalty,
    evaluate
  };
  if (typeof module !== 'undefined') module.exports = root.CKClinicRules;
})(typeof window === 'undefined' ? globalThis : window);
