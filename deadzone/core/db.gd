extends Node
## Усі ігрові дані: зброя, вороги, загін, база, місії. Баланс правиться тут.

const WEAPONS := {
	"glock17": {name="GLOCK 17", type="Пістолет", dmg=26.0, rpm=420, mag=17, reserve=102, auto=false, spread=1.1, ads_spread=0.25, recoil=[1.5, 0.5], kick=0.045, reload=1.7, range=45.0, noise=26.0, pellets=1, fov=60.0, price=0, tier=0, slot="secondary", weight=0.8, ammo=1, desc="Надійний табельний пістолет. Тихіший за гвинтівки — менше приваблює орду."},
	"mp5": {name="MP5", type="Пістолет-кулемет", dmg=24.0, rpm=800, mag=30, reserve=180, auto=true, spread=1.5, ads_spread=0.45, recoil=[0.75, 0.35], kick=0.025, reload=2.1, range=55.0, noise=30.0, pellets=1, fov=58.0, price=1200, tier=1, slot="primary", weight=1.0, ammo=2, desc="Швидкий і керований. Ідеальний для тісних коридорів метро."},
	"ak74": {name="AK-74", type="Штурмова гвинтівка", dmg=38.0, rpm=650, mag=30, reserve=150, auto=true, spread=1.7, ads_spread=0.3, recoil=[1.25, 0.55], kick=0.045, reload=2.4, range=120.0, noise=48.0, pellets=1, fov=54.0, price=0, tier=0, slot="primary", weight=1.25, ammo=3, desc="Перевірена роками. Потужна, але норовлива віддача."},
	"m4a1": {name="M4A1", type="Штурмова гвинтівка", dmg=34.0, rpm=780, mag=30, reserve=180, auto=true, spread=1.4, ads_spread=0.18, recoil=[0.85, 0.35], kick=0.032, reload=2.2, range=130.0, noise=46.0, pellets=1, fov=50.0, price=3200, tier=2, slot="primary", weight=1.2, ammo=3, desc="Точна модульна платформа з коліматором."},
	"shotgun": {name="PUMP SHOTGUN", type="Помпова рушниця", dmg=17.0, rpm=72, mag=7, reserve=42, auto=false, spread=4.2, ads_spread=3.0, recoil=[4.2, 1.0], kick=0.11, reload=0.62, range=26.0, noise=50.0, pellets=10, fov=62.0, price=1800, tier=1, slot="primary", weight=1.25, ammo=4, shells=true, desc="Відриває кінцівки впритул. Заряджається по одному набою."},
	"sniper": {name="SNIPER RIFLE", type="Снайперська гвинтівка", dmg=240.0, rpm=42, mag=5, reserve=30, auto=false, spread=5.0, ads_spread=0.0, recoil=[5.5, 0.8], kick=0.13, reload=3.1, range=400.0, noise=62.0, pellets=1, fov=16.0, price=4600, tier=2, slot="primary", weight=1.6, ammo=10, pierce=3, scope=true, desc="Пробиває кілька тіл наскрізь. Постріл чує весь район."},
	"lmg": {name="LMG", type="Кулемет", dmg=36.0, rpm=720, mag=100, reserve=200, auto=true, spread=2.6, ads_spread=0.7, recoil=[0.95, 0.75], kick=0.04, reload=4.6, range=110.0, noise=54.0, pellets=1, fov=56.0, price=6500, tier=3, slot="primary", weight=1.9, ammo=3, desc="Сто набоїв стрічкою. Важкий, гучний, зупиняє орду."},
}
const WEAPON_ORDER := ["glock17", "mp5", "ak74", "m4a1", "shotgun", "sniper", "lmg"]

## speed: [ходьба, біг]; reach — дистанція удару; hit — частка анімації, коли удар влучає
const ENEMIES := {
	"infected": {name="INFECTED", models=["infected_a", "infected_b", "infected_c"], hp=100.0, speed=[0.95, 2.7], anim=[0.95, 2.6], dmg=13.0, reach=1.75, cd=0.5, hit=0.5, sight=24.0, hear=1.0, scale=1.0, radius=0.32, reward=8, voice="infected", desc="Звичайні заражені. Поодинці повільні, але чують постріл за півкілометра і збираються в орду.", weak="Голова. Постріл у ногу валить на землю."},
	"runner": {name="RUNNER", models=["runner"], hp=75.0, speed=[1.6, 6.0], anim=[1.3, 5.2], dmg=11.0, reach=1.8, cd=0.2, hit=0.5, sight=34.0, hear=1.3, scale=1.0, radius=0.3, reward=14, voice="runner", desc="М'язи без шкіри, метаболізм на межі. Біжить зиґзаґом і стрибає з 7 метрів.", weak="Ноги — без них він лише повзе."},
	"brute": {name="BRUTE", models=["brute"], hp=900.0, speed=[1.3, 4.6], anim=[1.5, 4.9], dmg=38.0, reach=2.7, cd=1.0, hit=0.56, sight=30.0, hear=1.0, scale=1.32, radius=0.55, reward=90, voice="brute", desc="Гора м'язів. Таранить по прямій, удар по землі збиває з ніг усіх поруч.", weak="Голова. Після тарану на мить беззахисний."},
	"stalker": {name="STALKER", models=["stalker"], hp=260.0, speed=[1.7, 7.0], anim=[1.2, 5.6], dmg=30.0, reach=2.1, cd=0.6, hit=0.5, sight=45.0, hear=1.6, scale=1.06, radius=0.32, reward=70, voice="stalker", desc="Мисливець. Майже невидимий, поки не нападе. Заходить зі спини, б'є й зникає.", weak="Світло ліхтаря та влучання зривають маскування."},
	"titan": {name="TITAN", models=["titan"], hp=7500.0, speed=[1.9, 4.4], anim=[1.9, 5.5], dmg=55.0, reach=4.4, cd=1.2, hit=0.56, sight=90.0, hear=3.0, scale=2.15, radius=0.95, reward=900, voice="titan", boss=true, desc="Ядро епідемії. Три фази: удари, брили й ударні хвилі, а потім — лють.", weak="Розпечене ядро на грудях. Решта тіла броньована."},
	"subject_x": {name="SUBJECT X", models=["subject_x"], hp=4200.0, speed=[2.2, 6.4], anim=[1.9, 5.6], dmg=42.0, reach=3.1, cd=0.7, hit=0.55, sight=90.0, hear=3.0, scale=1.28, radius=0.45, reward=1200, voice="subject_x", boss=true, desc="Секретний зразок лабораторії. Телепортується ривками, метає плазму, гасить електрику.", weak="Імпланти на спині: влучання зриває регенерацію."},
}

const ALLIES := {
	"assault": {name="ШТУРМОВИК", callsign=["Крук", "Граніт", "Сокіл"], weapon="ak74", hp=160.0, dmg=1.0, acc=2.6, range=40.0, fire=0.105, burst=6, mag=30, speed=5.2, price=1500, desc="Лінія фронту. Стріляє чергами, кидає гранати в щільні групи."},
	"sniper": {name="СНАЙПЕР", callsign=["Тінь", "Яструб", "Мороз"], weapon="sniper", hp=110.0, dmg=0.75, acc=0.5, range=85.0, fire=1.7, burst=1, mag=5, speed=5.0, price=2200, desc="Знімає великих мутантів здалеку. Цілить у голову."},
	"medic": {name="МЕДИК", callsign=["Лікар", "Ліра", "Док"], weapon="mp5", hp=130.0, dmg=0.9, acc=3.0, range=30.0, fire=0.08, burst=7, mag=30, speed=5.4, price=2000, desc="Лікує тебе й загін у бою, піднімає поранених."},
	"engineer": {name="ІНЖЕНЕР", callsign=["Болт", "Кузня", "Реле"], weapon="shotgun", hp=145.0, dmg=0.8, acc=4.0, range=20.0, fire=0.9, burst=1, mag=7, speed=5.0, price=2400, desc="Ставить автоматичну турель і тримає вхід дробовиком."},
}

const BASE_PRICE := {credits=2500, scrap=60}
const BUILDINGS := {
	"armory": {name="АРСЕНАЛ", desc="Відкриває потужнішу зброю та дозволяє її вдосконалювати.", levels=[{c=800, s=40}, {c=1800, s=90}, {c=3600, s=180}], perk=["MP5, Shotgun · покращення до 1", "M4A1, Sniper · покращення до 2", "LMG · покращення до 3"]},
	"medbay": {name="МЕДПУНКТ", desc="Більше аптечок на вилазку, поранені бійці повертаються в стрій.", levels=[{c=600, s=30}, {c=1400, s=70}, {c=2800, s=140}], perk=["+1 аптечка · бійці лікуються", "+2 аптечки · +10 HP", "+3 аптечки · +25 HP"]},
	"workshop": {name="МАЙСТЕРНЯ", desc="Гранати й бронепластини власного виробництва.", levels=[{c=700, s=45}, {c=1600, s=95}, {c=3200, s=190}], perk=["+1 граната · +25 броні", "+2 гранати · +50 броні", "+3 гранати · +75 броні"]},
	"barracks": {name="КАЗАРМИ", desc="Місця для загону у вилазці.", levels=[{c=900, s=40}, {c=2000, s=90}, {c=4000, s=180}], perk=["1 боєць у загоні", "2 бійці у загоні", "3 бійці у загоні"]},
	"storage": {name="СКЛАД", desc="Більше набоїв із собою та пасивний збір брухту.", levels=[{c=500, s=30}, {c=1200, s=70}, {c=2400, s=140}], perk=["+20% набоїв · +10 брухту/вилазка", "+40% набоїв · +25 брухту", "+60% набоїв · +45 брухту"]},
	"defense": {name="ОБОРОНА", desc="Мури, вишки й турелі. Захищає ресурси від нападів на базу.", levels=[{c=700, s=60}, {c=1700, s=120}, {c=3400, s=240}], perk=["Відбиває 40% нападів", "Відбиває 70% нападів", "Відбиває 95% · трофеї з нападників"]},
}
const BUILDING_ORDER := ["armory", "medbay", "workshop", "barracks", "storage", "defense"]

const PERKS := {
	"vitality": {name="ВИТРИВАЛІСТЬ", desc="+15 до максимального здоров'я", max=5, base=350},
	"stamina": {name="ЛЕГЕНІ СПРИНТЕРА", desc="+20% запасу сил, швидше відновлення", max=4, base=300},
	"reload": {name="ШВИДКІ РУКИ", desc="Перезаряджання швидше на 8%", max=5, base=400},
	"recoil": {name="ТВЕРДИЙ ХВАТ", desc="Віддача менша на 8%", max=5, base=400},
	"scavenger": {name="МАРОДЕР", desc="+15% ресурсів зі знахідок", max=4, base=450},
	"organs": {name="ПРЕПАРАТОР", desc="+1% до шансу знайти орган мутанта (початково 5%)", max=5, base=500},
	"silent": {name="ТИХИЙ КРОК", desc="Мутанти помічають тебе на 10% пізніше", max=4, base=450},
}

const MISSIONS := [
	{id="city", name="ПОКИНУТЕ МІСТО", place="РАЙОН ОБОЛОНЬ · 06:40", danger=1, reward={credits=900, scrap=40}, enemies=["infected", "runner"], special="brute", desc="Знайти три контейнери Червоного Хреста та оживити радіовежу, щоб викликати евакуацію.", bonus=["Знищити 35 заражених", "Знайти схованку мародерів"]},
	{id="industrial", name="ПРОМИСЛОВА ЗОНА", place="ЗАВОД «АРСЕНАЛ-7» · 23:15", danger=2, reward={credits=1500, scrap=90}, enemies=["infected", "runner", "infected"], special="brute", desc="Запустити три генератори й утримати цех, поки качається паливо.", bonus=["Знищити 2 BRUTE", "Знайти схованку мародерів"]},
	{id="metro", name="МЕТРО", place="СТАНЦІЯ «ГЛИБОКА» · −64 М", danger=3, reward={credits=2200, scrap=110}, enemies=["infected", "runner"], special="stalker", desc="Увімкнути два щити живлення та зачистити гніздо сталкерів у тунелях.", bonus=["15 влучань у голову", "Знайти схованку мародерів"]},
	{id="lab", name="СЕКРЕТНА ЛАБОРАТОРІЯ", place="ОБ'ЄКТ 12 · РІВЕНЬ B4", danger=4, reward={credits=3200, scrap=150}, enemies=["runner", "infected", "stalker"], special="brute", desc="Забрати три зразки сироватки. За гермодверима тримають SUBJECT X.", bonus=["Знищити SUBJECT X", "Знайти схованку мародерів"]},
	{id="epicenter", name="ЕПІЦЕНТР ЗАРАЖЕННЯ", place="НУЛЬОВА ТОЧКА", danger=5, reward={credits=6000, scrap=300}, enemies=["infected", "runner", "runner", "stalker"], special="brute", desc="Закласти три заряди в гнізда та вбити TITAN.", bonus=["Знищити 60 мутантів", "Знайти схованку мародерів"]},
]

# --- рідкісні органи ---
const ORGAN_CHANCE := 0.05      ## базовий шанс за одне вбивство; навичка «ПРЕПАРАТОР» додає по 1%
const ORGANS := {
	"eye": {name="ОКО ЗАРАЖЕНОГО", prop="org_eye", price=220, desc="Зіниця досі реагує на світло. За такі очі лікарі торгуються до хрипоти."},
	"lungs": {name="ЛЕГЕНІ МУТАНТА", prop="org_lungs", price=340, desc="Удвічі більші за людські, вкриті пухирями. Фільтрують навіть отруйний газ."},
	"heart": {name="СЕРЦЕ ЗАРАЖЕНОГО", prop="org_heart", price=480, desc="Б'ється ще кілька годин після смерті. Основа більшості сироваток."},
	"gland": {name="ТОКСИЧНА ЗАЛОЗА", prop="org_gland", price=620, desc="Гроно міхурів із бойовим токсином. Рвонеш невдало — згориш живцем."},
	"brain": {name="МОЗОК СТАЛКЕРА", prop="org_brain", price=780, desc="Аномально розвинена кора. Подейкують, він бачить крізь стіни."},
	"implant": {name="ІМПЛАНТ ЗРАЗКА X", prop="org_implant", price=2400, desc="Плазмовий регенератор, що вріс у хребет. Чия це технологія — невідомо."},
	"core": {name="ЯДРО ТИТАНА", prop="org_core", price=3200, desc="Розпечене серце епідемії. Не холоне вже кілька місяців."},
}
## Що може випасти з кого: [орган, вага]
const ORGAN_DROP := {infected=[["eye", 6], ["lungs", 3], ["heart", 1]], runner=[["lungs", 5], ["eye", 3], ["heart", 2]], brute=[["heart", 6], ["gland", 4]], stalker=[["brain", 6], ["gland", 4]], subject_x=[["implant", 1]], titan=[["core", 1]]}

# --- завдання вижилих ---
## kind: item | bandit | kill | organ | explore | rescue
const QUESTS := {
	"pack": {name="Загублена посилка", from="trader", kind="item", prop="package", need=1, at=["crash", "farm", "village", "depot"], c=450, s=30, rep=1, ask="Мій кур'єр не дійшов. Посилка лежить десь там, де він упав. Принесеш запечатаною — не ображу.", hint="Знайди посилку", done="Печатка ціла. Оце я розумію — робота."},
	"organs": {name="Свіжий матеріал", from="doctor", kind="organ", need=2, c=900, s=40, rep=2, ask="Мені потрібні два органи мутантів, будь-які. Вони трапляються рідко, тож не різь усе підряд. Плачу більше за ринкову ціну.", hint="Принеси лікарці органи мутантів", done="Ще теплі... Завдяки тобі хтось доживе до весни."},
	"antidote": {name="Військова сироватка", from="doctor", kind="item", prop="antidote", need=1, at=["milbase", "depot", "substation", "ruins"], c=520, s=20, rep=1, ask="Військові покинули ампулу антидоту. Маячок ще працює. У мене троє з укусами, часу обмаль.", hint="Знайди ампулу антидоту", done="Встигли. Цього вистачить на всіх трьох."},
	"clean": {name="Дорожній податок", from="captain", kind="bandit", need=4, c=650, s=40, rep=2, ask="Мародери обклали дорогу даниною. Прибери чотирьох, і решта розбіжиться.", hint="Ліквідуй мародерів", done="Чув постріли аж тут. Дорога вільна."},
	"hunt": {name="Зачистка периметра", from="captain", kind="kill", need=25, c=380, s=25, rep=1, ask="Тварюки підходять до самого паркану. Двадцять п'ять — і мої хлопці виспляться.", hint="Знищ мутантів", done="Тихо вже другу годину. Дякую."},
	"explore": {name="Карта долини", from="leader", kind="explore", need=4, c=420, s=30, rep=1, ask="Наші карти ще довоєнні. Обійди чотири місця й розкажи, що там лишилося.", hint="Досліди нові місця", done="Тепер ми знаємо, куди слати людей."},
	"captive": {name="Брат Олени", from="leader", kind="rescue", need=1, at=["bandits"], c=900, s=60, rep=3, ask="Мародери тримають мого брата Данила у своєму таборі. Викупи, вкради, відбий — мені байдуже як. Просто поверни його.", hint="Звільни Данила з табору мародерів", done="Він живий. Я цього ніколи не забуду."},
	"brutes": {name="Велика дичина", from="wolf", kind="brute", need=2, c=800, s=50, rep=1, ask="Ми йдемо за двома здоровилами вже тиждень. Завалиш їх раніше за нас — віддамо нашу частку.", hint="Знищ двох BRUTE", done="Чиста робота. Вовки пам'ятають."},
}
const GOODS := {
	"ammo": {name="Набої до всієї зброї", c=90, raid=true}, "med": {name="Аптечка", c=120}, "gren": {name="Граната", c=100}, "armor": {name="Бронепластина", c=140},
}
