"""تبدیل معادل‌های فارسی کارت‌های قلب به اصطلاح انگلیسی: conv(متن) و edge(متن، جواب‌است؟). الگوی کار برای درس‌های دیگر؛ فهرست هر درس را خودش می‌خواهد."""
import re,glob,os
L='\u0621-\u06cc\u200c\u0654\u0670'
R=[]
def T(fa,en):
    fa=fa.replace(' ','[ \u200c]')
    R.append((re.compile(rf'(?<![{L}])(?:{fa})[\u0650\u0654]?(ه‌ست|‌ست|ست|ه|ن|‌ان)?(?![{L}])'),en))

# موج دوم؛ قبل از بقیه اجرا می‌شود
T('جداشدگی معکوس','paradoxical splitting');T('جداشدگی پهن و ثابت','wide fixed splitting');T('جداشدگی پهن','wide splitting');T('جداشدگی ثابت','fixed splitting');T('جداشدگی','splitting')
T('نزول X','X descent');T('نزول Y','Y descent');T('ضربهٔ دهلیزی','atrial kick');T('شیار دهلیزی(?: |‌)بطنی','AV groove')
T('ورید اجوف فوقانی','SVC');T('ورید اجوف تحتانی','IVC');T('گوشک دهلیز چپ','LA appendage')
T('سوفل میان(?: |‌)سیستولی','سوفل midsystolic');T('سوفل میان(?: |‌)دیاستولی','سوفل mid-diastolic');T('کلیک میان(?: |‌)سیستولی','midsystolic click');T('سوفل مداوم','سوفل continuous');T('چمباتمه(?: زدن)?','squatting')
T('ایست قلبی','cardiac arrest');T('ماساژ قلبی','chest compression');T('ماساژ سینوس(?: کاروتید)?','carotid sinus massage')
T('همی‌بلوک قدامی چپ|بلوک فاسیکل قدامی چپ','LAFB');T('همی‌بلوک خلفی چپ','LPFB');T('بلوک شاخهٔ چپ','LBBB');T('بلوک شاخهٔ راست','RBBB');T('بلوک شاخه‌ای','BBB');T('بلوک چپ','LBBB');T('بلوک راست','RBBB');T('بلوک کامل(?: قلب)?','complete heart block')
T('ضدانعقاد خوراکی','OAC');T('دوگانهٔ ضدپلاکت|ضدپلاکت دوگانه|دودارویی','DAPT')
T('داروی ضدالتهاب(?: غیراستروئیدی)?','NSAID');T('پارگی پلاک','plaque rupture');T('پارگی دیوارهٔ آزاد(?: بطن چپ| بطن)?|پارگی قلب','free wall rupture');T('پارگی سپتوم(?: بین بطنی)?','septal rupture');T('پارگی عضلهٔ پاپیلاری','papillary muscle rupture')
T('مقاومت کاذب','pseudoresistance');T('لنگش کاذب','pseudoclaudication');T('لنگش عروقی','vascular claudication');T('لنگش متناوب|لنگش','claudication')
T('اورژانس هیپرتانسیون','hypertensive emergency');T('بیماری شریان محیطی|شریان محیطی','PAD');T('سیانوز مرکزی و محیطی','سیانوز central و peripheral');T('سیانوز مرکزی','سیانوز central');T('سیانوز محیطی','سیانوز peripheral');T('سیانوز افتراقی','differential cyanosis')
T('دستگاه شوک خودکار','دستگاه AED');T('پیش‌دارو','prodrug');T('رگ کمکی(?: کلترال)?|رگ کلترال','collateral');T('گلبول سفید','WBC')
T('پس‌دپولاریزاسیون زودرس','EAD');T('پس‌دپولاریزاسیون دیررس','DAD');T('حجم پایان دیاستولی?','EDV');T('حجم پایان سیستولی?','ESV');T('حجم ضربه‌ای','stroke volume')
T('پرکاری تیروئید|هیپرتیروئیدی','hyperthyroidism');T('کم‌کاری تیروئید|هیپوتیروئیدی','hypothyroidism');T('خونریزی مغزی','ICH');T('خونریزی گوارشی','GI bleeding')
T('سوراخ VSD','VSD');T('سوراخ ASD','ASD');T('آمبولی PE','PE');T('دفیبریلاتور کاشتنی','ICD');T('مقاومت عروق ریه|مقاومت ریوی','PVR');T('مقاومت عروق محیطی|مقاومت محیطی','SVR');T('دریچهٔ بافتی','دریچهٔ bioprosthetic')
T('رفلاکس هپاتوژوگولار','hepatojugular reflux');T('جابه‌جایی عروق بزرگ|جابه‌جایی شریان‌های بزرگ','TGA');T('عصب راجعهٔ? حنجره(?:‌ای)?','عصب recurrent laryngeal')
T('نارسایی حاد و مزمن آئورت','AR حاد و مزمن');T('نارسایی قلب با EF حفظ‌شده|نارسایی با EF حفظ‌شده','HFpEF');T('نارسایی قلب با EF پایین|نارسایی با EF پایین','HFrEF')
T('هیپرتانسیون سیستولیک تنها|سیستولیک تنها','isolated systolic hypertension');T('هیپرتانسیون دیاستولیک تنها|دیاستولیک تنها','isolated diastolic hypertension');T('وازوواگال','vasovagal');T('سنکوپ وازوواگال','سنکوپ vasovagal');T('ادم پاپی','papilledema');T('پریکاردیت راجعه','recurrent pericarditis');T('غشایی','membranous');T('نارسایی مزمن بی‌علامت میترال','MR مزمن بی‌علامت');T('شیار بین(?: |‌)بطنی خلفی','posterior interventricular groove')
# موج چهارم
T('نبض دیکروتیک|دیکروتیک','نبض dicrotic');T('نبض آناکروتیک','نبض anacrotic');T('جزء آئورتی S2|جزء آئورتی صدای دوم','A2');T('جزء ریوی S2|جزء ریوی صدای دوم','P2')
T('سوراخ ثانویه|نوع ثانویه(?= با دستگاه)','نوع secundum');T('نوع اولیه(?= و نوع سینوس)','نوع primum');T('نوع سینوس وریدی','نوع sinus venosus')
T('نارسایی مزمن شدید میترال','MR مزمن شدید');T('نارسایی ثانویهٔ میترال','MR ثانویه');T('تنگی زیر دریچهٔ آئورت','subvalvular AS');T('تنگی بالای دریچهٔ آئورت','supravalvular AS')
T('داروی تنگ‌کنندهٔ رگ|تنگ‌کنندهٔ رگ','داروی vasoconstrictor');T('داروی گشادکنندهٔ رگ|گشادکنندهٔ رگ|وازودیلاتور','داروی vasodilator');T('پیس‌میکر(?: دائم)? دوحفره‌ای','پیس‌میکر dual-chamber');T('ریشهٔ آئورت','aortic root');T('مهارکننده(?:ٔ|‌های)? P2Y12|مهارکنندهٔ P2Y12','P2Y12 inhibitor');T('دریچهٔ مکانیکی','دریچهٔ mechanical')
T('سوفل تمام سیستولی|سوفل هولوسیستولیک|سوفل پان‌سیستولیک','سوفل holosystolic');T('تمام سیستولی','holosystolic');T('آلترنانس الکتریکی','electrical alternans');T('پیس‌میکر سه‌حفره‌ای \\(CRT\\)','دستگاه CRT')

T('شریان ساب‌کلاوین چپ|ساب‌کلاوین چپ','left subclavian')
# موج سوم
T('مرگ ناگهانی(?: قلبی)?','SCD');T('تاکی‌کاردی سینوسی','sinus tachycardia');T('برادی‌کاردی سینوسی','sinus bradycardia')
T('سندرم QT طولانی','LQTS');T('(?:فاصلهٔ )?QT اصلاح‌شده','QTc');T('گراهام استیل','Graham Steell');T('کوسمول','Kussmaul sign');T('تریل','thrill')
T('سکتهٔ ایسکمیک','ischemic stroke');T('(?:دریچهٔ )?آئورت دولتی|دریچهٔ دولتی','دریچهٔ bicuspid')
T('انحراف محور به چپ','left axis deviation');T('انحراف محور به راست','right axis deviation');T('پیس‌میکر دوبطنی','پیس‌میکر biventricular');T('شوک غیرسینکرونیزه','شوک unsynchronized');T('شوک سینکرونیزه','synchronized cardioversion')
T('آسیب کلیه (?:با|از) ماد(?:ه|هٔ) حاجب','contrast nephropathy');T('تست تیلت','tilt test');T('سلول کف‌آلود','foam cell');T('سلول(?:‌های)? عضلهٔ صاف','smooth muscle cell');T('بال پروانه|بال خفاش','bat wing')
T('دیورتیک لوپ','loop diuretic');T('ورید ریوی نابجا','anomalous pulmonary vein');T('تنگی شریان کلیه','renal artery stenosis');T('ادم ریهٔ ناگهانی','flash pulmonary edema');T('مجرای شریانی','ductus arteriosus');T('مانور واگ','vagal maneuver')
T('ایسکمی حاد اندام','acute limb ischemia');T('زخم وریدی','venous ulcer');T('سندرم آنتی‌فسفولیپید','APS');T('لوپوس','SLE');T('فاکتور روماتوئید','RF (فاکتور روماتوئید)');T('تست عملکرد ریه','PFT');T('کاتتر قلب راست','right heart catheterization')
T('اکوی مری \\(TEE\\)|اکوی مری','TEE');T('اکوی توراسیک \\(TTE\\)|اکوی توراسیک','TTE');T('کر(?:ه|هٔ) سیدنهام','Sydenham chorea');T('کره','chorea');T('اریتم مارژیناتوم','erythema marginatum');T('ندول زیرجلدی','subcutaneous nodule');T('ندول آشوف','ندول Aschoff')
T('قطع عضو','آمپوتاسیون');T('انگشت آبی','blue toe');T('آندوکاردیت دریچهٔ مصنوعی','آندوکاردیت prosthetic valve');T('دریچهٔ مصنوعی','prosthetic valve');T('گردن پره‌دار','webbed neck');T('آئورت صعودی','ascending aorta');T('آئورت نزولی','descending aorta')
T('پوست پرتقالی',"peau d'orange");T('رگ‌های کمکی','collateral');T('فشار متوسط ریه','mPAP');T('آنژین پرینزمتال|پرینزمتال','Prinzmetal angina');T('حجم پلاسما','plasma volume')

adj='(شدید|متوسط|خفیف|حاد|مزمن|پیشرفته|بی‌علامت|علامت‌دار|خالص|روماتیسمی|مادرزادی|جدید|ثانویه|اولیه|مقاوم|پایدار|ناپایدار|ایدیوپاتیک|حاد و شدید)'
def V(a,b,en):
    T(f'{a} {adj} {b}',en+r' \1'); T(f'{a} {b}',en)
V('تنگی','میترال','MS');V('نارسایی','میترال','MR');V('پرولاپس','میترال','MVP');T('پرولاپس دریچهٔ میترال','MVP')
V('تنگی','(?:دریچهٔ )?آئورت','AS');V('نارسایی','(?:دریچهٔ )?آئورت','AR');V('تنگی','پولمونر','PS');V('نارسایی','پولمونر','PR (نارسایی پولمونر)');V('تنگی','تریکوسپید','TS');V('نارسایی','تریکوسپید','TR')
T('تنهٔ اصلی (?:کرونر |شریان )?چپ|تنهٔ اصلی کرونر چپ','LMCA');T('(?:شریان )?کرونر راست','RCA');T('(?:شریان )?سیرکومفلکس','LCX')
T('(?:شریان )?نزولی قدامی(?: چپ)?','LAD');T('(?:شریان )?نزولی خلفی','PDA')
T('سندرم حاد کرونری بدون صعود(?: قطعهٔ)? ST|سندرم بدون صعود(?: قطعهٔ)? ST','NSTE-ACS');T('سندرم حاد کرونری|سندرم کرونری حاد|سندرم حاد','ACS')
T('انفارکتوس(?: حاد)?(?: میوکارد)? با صعود(?: قطعهٔ)? ST','STEMI');T('انفارکتوس(?: میوکارد)? بدون صعود(?: قطعهٔ)? ST','NSTEMI')
for a,b in dict(تحتانی='inferior',قدامی='anterior',خلفی='posterior',لترال='lateral',آنتروسپتال='anteroseptal').items(): T('انفارکتوس (?:حاد )?'+a,b+' MI')
T('انفارکتوس (?:حاد )?بطن راست','RV infarction');T('انفارکتوس(?: میوکارد| قلبی)?','MI')
T('صعود(?: قطعهٔ)? ST','ST elevation');T('افت(?: قطعهٔ)? ST','ST depression')
T('نوار قلب|نوار','ECG');T('عکس (?:قفسهٔ )?سینه|گرافی سینه','CXR')
T(f'نارسایی {adj} قلب(?:ی)?',r'HF \1');T('نارسایی سیستولیک?(?: قلب)?','HF سیستولیک');T('نارسایی دیاستولیک?(?: قلب)?','HF دیاستولیک');T('نارسایی قلب(?:ی)?','HF')
T('تاکی‌کاردی بطنی','VT');T('فیبریلاسیون بطنی','VF');T('تاکی‌کاردی فوق(?: |‌)بطنی(?: حمله‌ای)?','PSVT');T('تاکی‌کاردی حمله‌ای فوق(?: |‌)بطنی','PSVT');T('(?:ضربان|انقباض)(?:‌های)? زودرس بطنی','PVC');T('(?:ضربان|انقباض)(?:‌های)? زودرس دهلیزی','PAC')
T('فیبریلاسیون دهلیزی','AF');T('فلوتر دهلیزی','atrial flutter')
T('هیپرتروفی بطن چپ','LVH');T('هیپرتروفی بطن راست','RVH');T('هیپرتروفی دو بطن','biventricular hypertrophy')
T('فشار پایان دیاستول(?:ی)? بطن چپ','LVEDP');T('بطن چپ','LV');T('بطن راست','RV');T('دهلیز چپ','LA');T('دهلیز راست','RA')
T('فشار وج|وج','PCWP');T('فشار(?: ورید)? ژوگولار','JVP')
for i,w in enumerate('اول دوم سوم چهارم'.split(),1): T('صدای '+w+'(?: قلب)?(?! دیاستول)','S'+str(i))
T('صدای باز شدن(?: دریچه)?','opening snap');T('صدای تخلیه|صدای جهشی','ejection sound');T('کلیک جهشی','ejection click')
T('نبض متناقض|نبض پارادوکس','pulsus paradoxus');T('نبض دوقله‌ای','نبض bisferiens');T('نبض متناوب|نبض آلترنانس|پالسوس آلترنانس','pulsus alternans');T('همهمهٔ وریدی','venous hum');T('سوفل پستانی','mammary souffle')
T('(?:کاردیومیوپاتی )?دیلاته','DCM');T('کاردیومیوپاتی هیپرتروفیک انسدادی','HOCM');T('(?:کاردیومیوپاتی )?هیپرتروفیک','HCM');T('(?:کاردیومیوپاتی )?رستریکتیو','RCM');T('(?:کاردیومیوپاتی|دیسپلازی) آریتموژنیک(?: بطن راست| RV)?','ARVC')
T('پریکاردیت فشارنده','constrictive pericarditis');T('پنوموتوراکس فشارنده','tension pneumothorax')
T('(?:جراحی )?بای‌پس(?: کرونر| عروق کرونر)?(?! قلبی)','CABG');T('آنژیوپلاستی اولیه','Primary PCI');T('آنژیوپلاستی نجات(?:‌بخش)?','Rescue PCI');T('آنژیوپلاستی','PCI')
T('تترالوژی فالوت|تتراد فالوت|فالوت','TOF');T('مجرای PDA','PDA')
T('سکتهٔ مغزی','CVA');T('نارسایی مزمن کلیه|کلیهٔ مزمن|بیماری مزمن کلیه','CKD');T('نارسایی نهایی کلیه','ESRD');T('نارسایی حاد کلیه|آسیب حاد کلیه','AKI')
T('مهارکنندهٔ ACE','ACE inhibitor');T('ماده(?:ٔ|ی)? حاجب|مادهٔ حاجب','ماده کنتراست');T('تنگی‌نفس(?:ِ)? (?:حمله‌ای )?شبانه|تنگی نفس (?:حمله‌ای )?شبانه','PND')
T('مرگ ناگهانی قلبی','SCD');T('احیای پایه','BLS');T('احیای پیشرفته','ACLS');T('احیای قلبی(?: ریوی)?','CPR');T('ایست سینوسی','sinus arrest');T('گره(?:ِ|ٔ)? سینوسی','گره SA');T('گره دهلیزی(?: |‌)بطنی','گره AV')
T('برون‌ده(?: قلب)?','cardiac output');T('فشار نبض','pulse pressure');T('افترلود','afterload');T('پره‌لود','preload')
T('آنوریسم حقیقی','true aneurysm');T('آنوریسم کاذب','pseudoaneurysm');T('آنژین ناپایدار','unstable angina');T('آنژین پایدار','stable angina')
T('هیپرتانسیون ریوی|هیپرتانسیون ریه','pulmonary hypertension');T('فشار (?:شریان )?(?:ریوی|ریه)','PAP');T('فشار شریان ریوی','PAP')
T('ناک پریکارد','pericardial knock');T('پلاپ تومور','tumor plop');T('سینوس کرونر(?:ی)?','coronary sinus');T('پریود رفراکتری','refractory period')
T('اسپاسم کرونر','coronary spasm');T('هیپوتانسیون (?:ارتواستاتیک|وضعیتی)|افت وضعیتی','orthostatic hypotension');T('سنکوپ وازوواگال','سنکوپ vasovagal')
T('هیپرتانسیون مقاوم','resistant hypertension');T('(?:فشار(?:خون)? |هیپرتانسیون )روپوش سفید','white coat hypertension');T('(?:فشار(?:خون)? |هیپرتانسیون )مخفی','masked hypertension')
T('کاردیوورژن سینکرونیزه','synchronized cardioversion');T('سه‌دارویی','triple therapy');T('ضدپلاکت دوگانه|دودارویی','DAPT');T('ضدانعقاد خوراکی','OAC')
T('راه فرعی','accessory pathway');T('ضربان نابجا|هدایت نابجا','aberrancy');T('سابقهٔ سکته','سابقهٔ CVA');T('گرادیان','gradient');T('آمبولی متناقض|آمبولی پارادوکس','paradoxical emboli');T('ترومبوآمبولی وریدی','VTE')
T('سکته(?:ٔ)?','stroke')
for a,b in dict(ضدانعقاد='آنتی‌کوآگولان',ضدپلاکت='آنتی‌پلاکت',ضدآریتمی='آنتی‌آریتمی',ضدایسکمی='آنتی‌ایسکمیک',ضدآنژین='آنتی‌آنژین').items(): R.append((re.compile(a+'()'),b))
def conv(s):
    for r,en in R:
        def f(m):
            x=m.expand(en); suf=m.group(m.lastindex) if m.lastindex and m.group(m.re.groups) else ''
            suf=m.group(m.re.groups) or ''
            return x+(' هست' if (suf.startswith('ه') or suf.endswith('ست')) else ' هستن' if suf in('ن','‌ان') else '')
        s=r.sub(f,s)
    s=re.sub(r'([A-Za-z)])،',r'\1 و',s); s=re.sub(r'هست(ن?) هست\b',r'هست\1',s)
    return re.sub(' +',' ',s)

K={'شریان':'LAD|LCX|RCA|PDA در|LMCA','ورید':'SVC|IVC','حفرهٔ':'LV|RV|LA|RA','آریتمی':'VT|VF|AF|PVC|PAC|PSVT|AVNRT|atrial flutter|sinus','بلوک':'LBBB|RBBB|LAFB|LPFB|BBB|complete heart block','عارضهٔ':'RV infarction|septal rupture|free wall rupture|papillary muscle rupture|true aneurysm|pseudoaneurysm|paradoxical emboli|contrast nephropathy|cardiac arrest|ICH|SCD|VTE|flash|aberrancy|stroke','وضعیت':'JVP','تغییر':'ST elevation|ST depression','نمای':'bat wing|CXR','نوار':'ECG','پدیدهٔ':'wide|paradoxical splitting|fixed|splitting|atrial kick|EAD|DAD','موج':'X descent|Y descent','علامت':'Kussmaul|differential cyanosis|erythema|subcutaneous|Sydenham|chorea|hepatojugular|blue toe|vascular claudication|claudication|pseudoclaudication','حملهٔ':'PND|coronary spasm|orthostatic','فشار':'PCWP|PAP|mPAP|LVEDP','مقدار':'cardiac output|pulse pressure|EDV|ESV|stroke volume|WBC|QTc|gradient|afterload|preload|plasma volume|PVR|SVR|RF','صدای':'S1|S2|S3|S4|opening snap|pericardial knock|ejection|venous hum|mammary|midsystolic|tumor plop','مانور':'squatting|carotid sinus massage|vagal','نبض':'pulsus','درمان با':'PCI|CABG|Primary PCI|Rescue PCI|synchronized|DAPT|OAC|triple','انجام':'chest compression|right heart','داروی':'ACE inhibitor|NSAID|loop diuretic','تست':'tilt test|TEE|TTE|PFT','سلول':'smooth|foam','مجرای':'ductus','هیپرتروفی':'LVH|RVH','مسیر':'accessory','سنکوپ':'vasovagal','نوع':'isolated|HFpEF|HFrEF|membranous'}
M=sorted(((w,k) for k,v in K.items() for w in v.split('|')),key=lambda x:-len(x[0]))
def pre(x):
    for w,k in M:
        if re.match(re.escape(w)+r'(?![A-Za-z])',x): return k+' '
    return 'بیماری '
def edge(s,ans):
    s=s.replace('داروی داروی','داروی').replace('نوع نوع','نوع').replace('نبض نبض','نبض').strip()
    if re.match('[A-Za-z]',s): s=pre(s)+s
    if ans:
        b=s.rstrip('.'); m=re.search(r"یعنی ([A-Za-z0-9' \-]+)$",b)
        if m: b=b[:m.start()]+'نشونهٔ '+m[1]+' هست'
        elif re.search(r'[A-Za-z]$',b): b+=' هست'
        s=b+'.'
    return s
