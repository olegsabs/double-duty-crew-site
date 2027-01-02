"""GEO / AEO content for doubledutycrew.com: answer pages and city x service pages.

Owned by the GEO loop (see geo/README.md). build.py imports this module and renders the pages.
Rules for every text here: facts only, answer first, no "licensed/insured/contractor/moving/movers"
claims about us, no electrical or plumbing work offered, prices must match SITE in build.py.
"""

# Answer pages: one real question per page, the direct answer in the first paragraph.
# "updated" is shown on the page and in schema; bump it when the answer changes.
ANSWERS = [
    {
        "slug": "mount-tv-concrete-wall-condo",
        "updated": "2027-01-02",
        "sources": [("SANUS, BLT4 manual", "https://www.sanus.com/assets/products/blt4/documents/BLT4_IM_261023.pdf"), ("IKEA, furniture anchoring guide", "https://www.ikea.com/us/en/files/pdf/d4/4a/d44a59ef/just_a_moment_guide_2025.pdf"), ("Hilti, masonry anchor bulletin", "https://files-ask.hilti.com/original/pk/pkekf7raoo.pdf")],
        "services": ["tv-mounting"],
        "en": {
            "q": "Can you mount a TV on a concrete wall in a Florida condo?",
            "a": "Yes. A concrete wall holds a TV very securely with a hammer drill and concrete anchors, as long as your building allows drilling there. In South Florida condo towers the outside walls are usually poured concrete or block, while walls between rooms are often drywall on metal studs, which need different anchors. Double Duty Crew mounts one TV up to 55 inches on your bracket from $[W1] and 56-65 inches from $[W1L]; a concrete, block or metal-stud wall adds $[W1a].",
            "steps": ["Tell us the TV size, the bracket type (fixed, tilting or full-motion) and send a photo of the wall.",
                      "Not sure what the wall is made of? IKEA's anchoring guide gives two quick tests. If a push pin goes in easily, it is most likely drywall. Knock: a wall on studs often sounds hollow, a solid one does not. These tests do not tell poured concrete from block, and block can be hollow or filled. That matters: for its BLT4 mount SANUS asks for solid concrete at least 8 inches thick or block of at least 8 x 8 x 16 inches. A small test hole in a hidden spot often shows more. We check for hidden wiring and pipes before drilling.",
                      "We drill with a hammer drill and set concrete screws or sleeve anchors rated for the TV and bracket weight. The wall matters as much as the anchors. For one of its large mounts SANUS asks for a wall that can hold five times the weight of the TV and mount together, and says drywall alone will not do.",
                      "The TV is leveled, cables are tidied in a paintable surface cover, and dust is vacuumed.",
                      "Before the visit, ask your building about drilling hours, walls where drilling is not allowed and whether vendors need a certificate of insurance (COI)."],
            "note": "Relocating an outlet or running power inside the wall is electrical work for a licensed electrician; we don't do it.",
        },
        "ru": {
            "q": "Можно ли повесить телевизор на бетонную стену в кондо во Флориде?",
            "a": "Да. На бетонной стене телевизор держится очень надёжно: нужен перфоратор и анкеры по бетону, и разрешение здания сверлить в этом месте. В кондо Южной Флориды наружные стены обычно из бетона или блока, а стены между комнатами часто из гипсокартона на металлических стойках, там нужен другой крепёж. Double Duty Crew вешает один телевизор до 55 дюймов на ваш кронштейн от $[W1], 56–65 дюймов от $[W1L]; бетон, блок или металлические стойки добавляют $[W1a].",
            "steps": ["Напишите размер ТВ, тип кронштейна (фиксированный, наклонный, поворотный) и пришлите фото стены.",
                      "Не знаете, из чего стена? В инструкции IKEA по креплению мебели есть две быстрые проверки. Канцелярская кнопка легко входит в стену: скорее всего, это гипсокартон. Постучите: стена на стойках часто звучит пусто, сплошная нет. Отличить литой бетон от блока так не получится, а блок бывает пустотелым и заполненным. Это важно: для кронштейна BLT4 SANUS просит сплошной бетон толщиной от 8 дюймов (20 см) или блок не меньше 8 x 8 x 16 дюймов (20 x 20 x 41 см). Больше часто покажет маленькое пробное отверстие в незаметном месте. Перед сверлением мы проверяем, нет ли в стене проводов и труб.",
                      "Сверлим перфоратором и ставим анкеры по бетону под вес телевизора и кронштейна. Стена важна не меньше анкеров. Для одного из своих больших кронштейнов SANUS требует стену, которая выдержит пятикратный вес телевизора вместе с кронштейном, и пишет, что один гипсокартон не удержит.",
                      "Выставляем по уровню, провода укладываем в кабель-канал под покраску, пыль убираем пылесосом.",
                      "До визита узнайте в доме, в какие часы можно сверлить, в каких стенах нельзя и просят ли у исполнителей страховой сертификат (COI)."],
            "note": "Перенести розетку или протянуть питание внутри стены — работа лицензированного электрика, мы её не делаем.",
        },
        "uk": {
            "q": "Чи можна повісити телевізор на бетонну стіну в кондо у Флориді?",
            "a": "Так. На бетонній стіні телевізор тримається дуже надійно: потрібен перфоратор і анкери по бетону, і щоб будинок дозволяв там свердлити. У кондо Південної Флориди зовнішні стіни зазвичай з бетону або блоку, а стіни між кімнатами часто з гіпсокартону на металевих стійках, там потрібне інше кріплення. Double Duty Crew вішає один телевізор до 55 дюймів на ваш кронштейн від $[W1], 56–65 дюймів від $[W1L]; бетон, блок або металеві стійки додають $[W1a].",
            "steps": ["Напишіть розмір ТВ, тип кронштейна (фіксований, похилий, поворотний) і надішліть фото стіни.",
                      "Не знаєте, з чого стіна? В інструкції IKEA з кріплення меблів є дві швидкі перевірки. Канцелярська кнопка легко входить у стіну: найімовірніше, це гіпсокартон. Постукайте: стіна на стійках часто звучить порожньо, суцільна ні. Відрізнити литий бетон від блока так не вийде, а блок буває порожнистим і заповненим. Це важливо: для кронштейна BLT4 SANUS просить суцільний бетон завтовшки від 8 дюймів (20 см) або блок не менший за 8 x 8 x 16 дюймів (20 x 20 x 41 см). Більше часто покаже маленький пробний отвір у непомітному місці. Перед свердлінням ми перевіряємо, чи немає в стіні проводів і труб.",
                      "Свердлимо перфоратором і ставимо анкери по бетону під вагу телевізора і кронштейна. Стіна важлива не менше за анкери. Для одного зі своїх великих кронштейнів SANUS вимагає стіну, яка витримає вагу телевізора разом із кронштейном, помножену на пʼять, і пише, що сам гіпсокартон не втримає.",
                      "Виставляємо за рівнем, дроти вкладаємо в кабель-канал під фарбування, пил прибираємо пилососом.",
                      "До візиту дізнайтеся в будинку, у які години можна свердлити, у яких стінах не можна і чи просять у виконавців страховий сертифікат (COI)."],
            "note": "Перенести розетку чи протягнути живлення всередині стіни — робота ліцензованого електрика, ми її не робимо.",
        },
    },
    {
        "slug": "tv-mounting-cost-sunny-isles-aventura",
        "updated": "2026-12-15",
        "services": ["tv-mounting"],
        "en": {
            "q": "How much does TV mounting cost in Sunny Isles Beach, Aventura and Hallandale Beach?",
            "a": "At Double Duty Crew, mounting one TV up to 55 inches on your bracket costs $[W1] on drywall with wood studs, 56-65 inches is $[W1L]; concrete, block or metal-stud walls add $[W1a]. Hiding the cords under a wall cover is $[W1d] for the work, and you buy the cover; a soundbar $[W1c], and a second TV in the same visit is $[W1g] off. TVs of 66 to 85 inches are $[W2].",
            "steps": ["The price depends on TV size, wall type and the bracket (full-motion takes longer).",
                      "A second TV in the same visit costs less than a separate trip.",
                      "We can buy a bracket for you at store price, or install yours.",
                      "Text a photo of the wall and the TV model to (754) 231-0767 and you get a fixed quote before we come."],
            "note": "Running wires or power inside the wall is electrical work and is not part of our service.",
        },
        "ru": {
            "q": "Сколько стоит повесить телевизор в Sunny Isles Beach, Aventura и Hallandale Beach?",
            "a": "В Double Duty Crew монтаж одного телевизора до 55 дюймов на ваш кронштейн стоит $[W1], если стена из гипсокартона с деревянными стойками, 56–65 дюймов — $[W1L]; бетон, блок или металлические стойки +$[W1a]. Спрятать провода в кабель-канал по стене $[W1d] за работу, сам короб покупаете вы; саундбар $[W1c], второй телевизор за тот же приезд на $[W1g] дешевле. ТВ 66–85 дюймов — $[W2].",
            "steps": ["Цена зависит от размера ТВ, типа стены и кронштейна (поворотный дольше).",
                      "Второй телевизор за тот же приезд дешевле отдельного выезда.",
                      "Кронштейн покупаете вы: пришлём ссылку на подходящий или повесим ваш.",
                      "Пришлите фото стены и модель ТВ на (754) 231-0767 — назовём точную цену до приезда."],
            "note": "Провода или питание внутри стены — работа электрика, в нашу услугу не входит.",
        },
        "uk": {
            "q": "Скільки коштує повісити телевізор у Sunny Isles Beach, Aventura та Hallandale Beach?",
            "a": "У Double Duty Crew монтаж одного телевізора до 55 дюймів на ваш кронштейн коштує $[W1] на гіпсокартон із дерев'яними стійками, 56–65 дюймів: $[W1L]; бетон, блок або металеві стійки +$[W1a]. Сховати дроти в кабель-канал по стіні $[W1d] за роботу, сам короб купуєте ви; саундбар $[W1c], другий телевізор за той самий приїзд на $[W1g] дешевше. ТВ 66–85 дюймів: $[W2].",
            "steps": ["Ціна залежить від розміру ТВ, типу стіни та кронштейна (поворотний довше).",
                      "Другий телевізор за той самий приїзд дешевший за окремий виїзд.",
                      "Кронштейн купуєте ви: надішлемо посилання на відповідний або повісимо ваш.",
                      "Надішліть фото стіни і модель ТВ на (754) 231-0767 — назвемо точну ціну до приїзду."],
            "note": "Дроти чи живлення всередині стіни — робота електрика, до нашої послуги не входить.",
        },
    },
    {
        "slug": "hide-tv-wires-condo",
        "updated": "2026-12-28",
        "services": ["tv-mounting"],
        "en": {
            "q": "Can a handyman hide TV wires in a condo wall?",
            "a": "Yes, on the wall, not inside it. On a concrete condo wall the wires go into a slim paintable cover on the surface, because solid concrete has no hollow space to run them through. A handyman can do that in the same visit as the TV; at Double Duty Crew the work is $[W1d] and you buy the cover. Cutting into the wall to run cables or power inside it, or adding an outlet behind the TV, is electrical work that needs a licensed electrician, and in a condo usually the association's approval too.",
            "steps": ["Surface cover: a slim channel from the TV down to the outlet, painted to match the wall.",
                      "The TV's own HDMI cable can share the cover; the power cord never goes inside the wall.",
                      "A console or shelf under the TV can hide the rest.",
                      "For an outlet behind the TV, hire a licensed electrician first; we mount the TV after.",
                      "Do not cut a channel into condo concrete on your own: it can hide steel, pipes or cables, and the wall may belong to the building."],
            "note": "Double Duty Crew does surface cable covers only and no electrical work.",
        },
        "ru": {
            "q": "Может ли мастер на час спрятать провода от телевизора в стене кондо?",
            "a": "Да, но по стене, а не внутри неё. На бетонной стене кондо провода прячут в тонкий кабель-канал по поверхности, который красится в цвет стены: внутри сплошного бетона нет пустоты, куда их протянуть. Мастер на час делает это за тот же визит, что и телевизор; у Double Duty Crew работа стоит $[W1d], кабель-канал покупаете вы. Штробить стену, тянуть кабель или питание внутри неё и ставить розетку за телевизором — работа лицензированного электрика, а в кондо обычно нужно ещё и разрешение ассоциации.",
            "steps": ["Кабель-канал: тонкий короб от ТВ до розетки, красится в цвет стены.",
                      "HDMI-кабель самого телевизора можно уложить туда же; шнур питания внутрь стены не прячем.",
                      "Остальное прячет тумба или полка под телевизором.",
                      "Если нужна розетка за ТВ, сначала электрик, потом мы вешаем телевизор.",
                      "Не штробите бетон в кондо сами: внутри может быть арматура, трубы или кабели, а сама стена может принадлежать дому."],
            "note": "Double Duty Crew делает только кабель-каналы по стене и не делает электрику.",
        },
        "uk": {
            "q": "Чи може майстер на годину сховати дроти від телевізора в стіні кондо?",
            "a": "Так, але по стіні, а не всередині неї. На бетонній стіні кондо дроти ховають у тонкий кабель-канал по поверхні, який фарбується в колір стіни: усередині суцільного бетону немає порожнини, куди їх протягнути. Майстер на годину робить це за той самий візит, що й телевізор; у Double Duty Crew робота коштує $[W1d], кабель-канал купуєте ви. Штробити стіну, тягнути кабель чи живлення всередині неї і ставити розетку за телевізором — робота ліцензованого електрика, а в кондо зазвичай потрібен ще й дозвіл асоціації.",
            "steps": ["Кабель-канал: тонкий короб від ТВ до розетки, фарбується в колір стіни.",
                      "HDMI-кабель самого телевізора можна вкласти туди ж; шнур живлення всередину стіни не ховаємо.",
                      "Решту ховає тумба або полиця під телевізором.",
                      "Якщо потрібна розетка за ТВ, спочатку електрик, потім ми вішаємо телевізор.",
                      "Не штробіть бетон у кондо самі: усередині може бути арматура, труби або кабелі, а сама стіна може належати будинку."],
            "note": "Double Duty Crew робить лише кабель-канали по стіні і не робить електрику.",
        },
    },
    {
        "slug": "ikea-pax-assembly-time",
        "updated": "2026-12-29",
        "sources": [("IKEA, PAX ceiling height", "https://www.ikea.com/us/en/customer-service/knowledge/articles/34ee2b73-e0e1-4449-8722-3f831d691a2d.html"), ("IKEA, PAX wall anchoring", "https://www.ikea.com/us/en/customer-service/pax-wall-anchoring-pub3b2d6060/")],
        "services": ["furniture-assembly"],
        "en": {
            "q": "How long does it take to assemble an IKEA PAX wardrobe or an IKEA bed?",
            "a": "For an experienced assembler, an IKEA bed frame usually takes 1 to 2 hours and a PAX wardrobe frame with doors takes 2 to 4 hours, more with many drawers and interior fittings. Double Duty Crew prices assembly by the model: bed frame up to queen from $[A1] (king from $[A1k]), PAX from $[A4] per section, visit minimum with furniture $[MINF]. Fixing a PAX to the wall is part of its price; other tall pieces are anchored for $[S1] each.",
            "steps": ["Send the IKEA order list or a photo of the boxes; we send the total before coming.",
                      "IKEA now sells a PAX frame that is built standing and fixed to the wall with its own rail. The tall one needs a ceiling of at least 93 1/4 inches, or 94 1/2 inches with sliding doors; the lower one needs 79 1/2 or 80 3/4 inches. The older PAX could also be built on the floor, but the 93-inch frame then needs at least 8 feet (244 cm) of ceiling to stand up. Not sure which one you have? Send a photo of the box label. Lights on top need more. Two people are faster either way.",
                      "Tall furniture is anchored to the wall against tip-over. IKEA calls tip-over one of the most serious safety issues in home furnishing, and its guide matches the fixing to the wall: a screw into a wood stud, a plug in drywall without a stud or in solid masonry, a toggle in a hollow wall. In concrete we use concrete anchors.",
                      "Boxes and packaging are broken down and taken to your building's trash room."],
            "note": "",
        },
        "ru": {
            "q": "Сколько времени занимает сборка шкафа IKEA PAX или кровати IKEA?",
            "a": "У опытного сборщика кровать IKEA обычно занимает 1–2 часа, каркас шкафа PAX с дверями — 2–4 часа, дольше с ящиками и наполнением. Double Duty Crew считает сборку по модели: каркас кровати до queen от $[A1] (king от $[A1k]), PAX от $[A4] за секцию, минимальный выезд с мебелью $[MINF]. Крепление PAX к стене входит в его цену; другую высокую мебель крепим за $[S1] за предмет.",
            "steps": ["Пришлите список заказа IKEA или фото коробок — назовём сумму до приезда.",
                      "Сейчас IKEA продаёт каркас PAX, который собирают стоя и крепят к стене на его собственную рейку. Высокому нужен потолок не ниже 237 см (93 1/4 дюйма), с раздвижными дверями 240 см (94 1/2), низкому 202 или 205 см (79 1/2 или 80 3/4 дюйма). Прежний PAX можно было собирать и на полу, но каркасу 236 см тогда нужен потолок не ниже 244 см, чтобы его поднять. Не знаете, какой у вас? Пришлите фото этикетки на коробке. Для подсветки сверху нужно ещё больше. Вдвоём быстрее в обоих случаях.",
                      "Высокую мебель крепим к стене от опрокидывания. IKEA называет опрокидывание мебели одной из самых серьёзных угроз безопасности в доме и подбирает крепёж по стене: шуруп в деревянную стойку, дюбель в гипсокартон без стойки или в сплошную кладку, складной анкер в пустотелую стену. В бетон ставим анкеры по бетону.",
                      "Коробки и упаковку разбираем и относим в мусорную комнату здания."],
            "note": "",
        },
        "uk": {
            "q": "Скільки часу займає збирання шафи IKEA PAX або ліжка IKEA?",
            "a": "У досвідченого збирача ліжко IKEA зазвичай займає 1–2 години, каркас шафи PAX з дверима — 2–4 години, довше з шухлядами і наповненням. Double Duty Crew рахує збирання за моделлю: каркас ліжка до queen від $[A1] (king від $[A1k]), PAX від $[A4] за секцію, мінімальний виїзд із меблями $[MINF]. Кріплення PAX до стіни входить у його ціну; інші високі меблі кріпимо за $[S1] за предмет.",
            "steps": ["Надішліть список замовлення IKEA або фото коробок — назвемо суму до приїзду.",
                      "Зараз IKEA продає каркас PAX, який збирають стоячи й кріплять до стіни на його власну рейку. Високому потрібна стеля не нижче 237 см (93 1/4 дюйма), з розсувними дверима 240 см (94 1/2), низькому 202 або 205 см (79 1/2 або 80 3/4 дюйма). Попередній PAX можна було збирати й на підлозі, але каркасу 236 см тоді потрібна стеля не нижче 244 см, щоб його підняти. Не знаєте, який у вас? Надішліть фото етикетки на коробці. Для підсвітки зверху потрібно ще більше. Удвох швидше в обох випадках.",
                      "Високі меблі кріпимо до стіни від перекидання. IKEA називає перекидання меблів однією з найсерйозніших загроз безпеці в домі й добирає кріплення за стіною: шуруп у деревʼяну стійку, дюбель у гіпсокартон без стійки або в суцільну кладку, складаний анкер у порожнисту стіну. У бетон ставимо анкери по бетону.",
                      "Коробки і пакування розбираємо і відносимо до сміттєвої кімнати будівлі."],
            "note": "",
        },
    },
    {
        "slug": "close-condo-for-summer-checklist",
        "updated": "2026-12-29",
        "sources": [("FPL, away checklist", "https://newsroom.fpl.com/index.php?s=31538&item=30866"), ("FPL, AC tips", "https://www.fpl.com/blog/ask-the-expert/ac-tips.html")],
        "services": ["home-setup"],
        "en": {
            "q": "How do I close my South Florida condo for the summer? (snowbird checklist)",
            "a": "Before leaving a South Florida condo for the summer: shut the main water valve (not if the unit has fire sprinklers), set the AC to keep humidity down rather than turning it off, empty the fridge and, if you switch it off, prop its doors open, bring balcony furniture inside, unplug electronics, and arrange for someone to check the unit after storms. Double Duty Crew does a closing visit from $[H3] with a photo report.",
            "steps": ["Water: main valve off, unless your unit has fire sprinklers. Then leave the main valve open and close the valves to the washer, dishwasher, sinks and toilets. Ice maker off, water heater set per your building's rules.",
                      "Air: a fresh filter and the AC left on, not off. FPL's away checklist says 77 °F for a condo or apartment with a non-programmable thermostat; for months away its energy expert says 78–82 °F, with humidity kept below 60%.",
                      "Kitchen: fridge emptied and cleaned, or left running with nothing perishable.",
                      "Balcony: furniture, plants and anything loose brought inside before hurricane season, except a propane cylinder: it must never be stored indoors.",
                      "Electronics unplugged, windows and doors locked, photos of every room for your records.",
                      "Leave a key and contact with the front desk or your manager for storm checks. FPL suggests having someone check the home every two weeks."],
            "note": "AC, plumbing or electrical problems we find go on the photo report for a licensed pro; we don't repair them.",
        },
        "ru": {
            "q": "Как закрыть кондо во Флориде на лето? (чек-лист для сезонных владельцев)",
            "a": "Перед отъездом из кондо в Южной Флориде на лето: перекройте главный кран воды (но не при пожарных спринклерах), оставьте кондиционер работать против влажности, а не выключайте, освободите холодильник, а если выключаете, оставьте дверцы приоткрытыми, занесите мебель с балкона, выключите технику из розеток и договоритесь, кто проверит квартиру после шторма. Double Duty Crew закрывает квартиру от $[H3] с фотоотчётом.",
            "steps": ["Вода: закройте главный кран, если в квартире нет пожарных спринклеров. Если они есть, главный кран оставьте открытым и перекройте краны стиральной и посудомоечной машин, раковин и унитазов. Ледогенератор выключен, бойлер по правилам здания.",
                      "Воздух: новый фильтр, кондиционер оставляем включённым. В чек-листе FPL на время отъезда для кондо и квартир с обычным термостатом без программ указано 77 °F; если уезжаете на месяцы, эксперт FPL советует 78–82 °F и влажность ниже 60%.",
                      "Кухня: холодильник пустой и чистый или работает без скоропортящегося.",
                      "Балкон: мебель, растения и всё незакреплённое — внутрь до сезона ураганов, кроме баллона с пропаном: в помещении его хранить нельзя.",
                      "Техника из розеток, окна и двери закрыты, фото каждой комнаты на память.",
                      "Ключ и контакт — на ресепшене или у управляющего для проверок после шторма. FPL советует, чтобы кто-то проверял жильё раз в две недели."],
            "note": "Проблемы с кондиционером, сантехникой или электрикой отмечаем в фотоотчёте для лицензированного мастера; сами не чиним.",
        },
        "uk": {
            "q": "Як закрити кондо у Флориді на літо? (чек-лист для сезонних власників)",
            "a": "Перед від'їздом з кондо в Південній Флориді на літо: перекрийте головний кран води (але не за наявності пожежних спринклерів), залиште кондиціонер працювати проти вологості, а не вимикайте, звільніть холодильник, а якщо вимикаєте, залиште дверцята прочиненими, занесіть меблі з балкона, вимкніть техніку з розеток і домовтеся, хто перевірить квартиру після шторму. Double Duty Crew закриває квартиру від $[H3] з фотозвітом.",
            "steps": ["Вода: закрийте головний кран, якщо у квартирі немає пожежних спринклерів. Якщо вони є, головний кран залиште відкритим і перекрийте крани пральної та посудомийної машин, раковин і унітазів. Льодогенератор вимкнений, бойлер за правилами будівлі.",
                      "Повітря: новий фільтр, кондиціонер залишаємо увімкненим. У чек-листі FPL на час відʼїзду для кондо і квартир зі звичайним термостатом без програм вказано 77 °F; якщо їдете на місяці, експертка FPL радить 78–82 °F і вологість нижче 60%.",
                      "Кухня: холодильник порожній і чистий або працює без швидкопсувного.",
                      "Балкон: меблі, рослини і все незакріплене — всередину до сезону ураганів, крім балона з пропаном: у приміщенні його зберігати не можна.",
                      "Техніка з розеток, вікна і двері зачинені, фото кожної кімнати на пам'ять.",
                      "Ключ і контакт — на ресепшені або в керуючого для перевірок після шторму. FPL радить, щоб хтось перевіряв житло раз на два тижні."],
            "note": "Проблеми з кондиціонером, сантехнікою чи електрикою позначаємо у фотозвіті для ліцензованого майстра; самі не ремонтуємо.",
        },
    },
    {
        "slug": "condo-balcony-hurricane-prep",
        "updated": "2026-12-29",
        "sources": [("National Weather Service, Miami", "https://www.weather.gov/mfl/hurricanes")],
        "services": ["home-setup", "heavy-lifting"],
        "en": {
            "q": "How do I prepare a condo balcony for a hurricane in Miami-Dade or Broward?",
            "a": "Bring everything off the balcony that wind can lift: furniture, planters, the grill, decor and cushions. Do not bring a propane cylinder inside: indoors a leak can cause a fire or an explosion. Close and lock sliding doors, lower blinds, move valuables away from glass, and follow your building's shutter and evacuation instructions. If you are away, Double Duty Crew can do the storm prep and send photos, from $[H3].",
            "steps": ["Balcony cleared completely; heavy planters moved inside by two people. The propane cylinder comes off the grill and stays out of the condo, the storage room and the garage: ask your building or a propane dealer where it can go before the storm. When: a hurricane watch means hurricane winds are possible, a warning means they are expected. They come 48 and 36 hours before tropical-storm-force winds, and once those start it is hard to prepare. The National Weather Service says to prepare to bring in furniture and loose items at the watch.",
                      "Sliding doors locked, towels at door tracks where water gets in.",
                      "Shutters or panels: your building's rules decide who installs them; we can help with ones that go up without tools, following the building's instructions.",
                      "Fridge set cold, electronics unplugged, photos of each room sent to you.",
                      "After the storm: a walk-through with photos of anything that needs a licensed pro."],
            "note": "We do not do roof, window replacement, electrical or structural work.",
        },
        "ru": {
            "q": "Как подготовить балкон кондо к урагану в Miami-Dade или Broward?",
            "a": "Уберите с балкона всё, что может поднять ветер: мебель, кашпо, гриль, декор и подушки. Баллон с пропаном в квартиру не заносите: утечка в помещении может привести к пожару или взрыву. Закройте и заприте раздвижные двери, опустите жалюзи, уберите ценное от стёкол и следуйте указаниям здания по ставням и эвакуации. Если вас нет во Флориде, Double Duty Crew подготовит квартиру к шторму и пришлёт фото, от $[H3].",
            "steps": ["Балкон полностью пустой; тяжёлые кашпо заносим вдвоём. Баллон с пропаном отсоединяют от гриля, и ему не место ни в квартире, ни в кладовой, ни в гараже: до шторма спросите у здания или у продавца пропана, куда его деть. Когда: «hurricane watch» значит, что ураганный ветер возможен, «hurricane warning», что его ждут. Их объявляют за 48 и за 36 часов до ветра силы тропического шторма, а когда он начнётся, готовиться уже трудно. Национальная метеослужба советует готовиться заносить мебель и незакреплённые вещи уже при watch.",
                      "Раздвижные двери заблокированы, полотенца у направляющих, где затекает вода.",
                      "Ставни и панели: кто их ставит, решают правила здания; поможем с теми, что ставятся без инструмента по инструкции здания.",
                      "Ставим холодильник на холод, выключаем технику из розеток и присылаем вам фото каждой комнаты.",
                      "После шторма: обход с фото всего, где нужен лицензированный мастер."],
            "note": "Крышу, замену окон, электрику и несущие конструкции мы не делаем.",
        },
        "uk": {
            "q": "Як підготувати балкон кондо до урагану в Miami-Dade або Broward?",
            "a": "Приберіть з балкона все, що може підняти вітер: меблі, вазони, гриль, декор і подушки. Балон із пропаном у квартиру не заносьте: витік у приміщенні може призвести до пожежі або вибуху. Зачиніть і замкніть розсувні двері, опустіть жалюзі, відсуньте цінне від скла і виконуйте вказівки будівлі щодо віконниць та евакуації. Якщо вас немає у Флориді, Double Duty Crew підготує квартиру до шторму і надішле фото, від $[H3].",
            "steps": ["Балкон повністю порожній; важкі вазони заносимо вдвох. Балон із пропаном від'єднують від гриля, і йому не місце ні у квартирі, ні в коморі, ні в гаражі: до шторму запитайте в будівлі або в продавця пропану, куди його подіти. Коли: «hurricane watch» означає, що ураганний вітер можливий, «hurricane warning», що його чекають. Їх оголошують за 48 і за 36 годин до вітру сили тропічного шторму, а коли він почнеться, готуватися вже важко. Національна метеослужба радить готуватися заносити меблі й незакріплені речі, щойно оголосять watch.",
                      "Розсувні двері заблоковані, рушники біля напрямних, де затікає вода.",
                      "Віконниці й панелі: хто їх ставить, вирішують правила будівлі; допоможемо з тими, що ставляться без інструмента за інструкцією будівлі.",
                      "Ставимо холодильник на холод, вимикаємо техніку з розеток і надсилаємо вам фото кожної кімнати.",
                      "Після шторму: обхід з фото всього, де потрібен ліцензований майстер."],
            "note": "Дах, заміну вікон, електрику і несучі конструкції ми не робимо.",
        },
    },
    {
        "slug": "condo-building-rules-handyman",
        "updated": "2026-12-15",
        "services": ["furniture-assembly", "heavy-lifting", "tv-mounting"],
        "en": {
            "q": "What do Miami condo buildings require before a handyman or furniture delivery?",
            "a": "Many oceanfront condo towers in Bal Harbour, Sunny Isles Beach and Aventura set work hours (often weekdays only), require booking the service elevator, ask for the vendor's name on a guest or work list, and many ask vendors for a certificate of insurance (COI). Ask your management office for its vendor rules before booking anyone.",
            "steps": ["Ask management: allowed work hours, noise rules for drilling, service-elevator booking.",
                      "Ask whether vendors need a COI and what it must name; tell us before booking.",
                      "Put the crew's name on the front-desk list and book the elevator for the estimated hours.",
                      "Protect floors and elevator pads; packaging leaves with the crew or goes to the trash room."],
            "note": "Rules differ by building and change; your association's written rules are the source of truth.",
        },
        "ru": {
            "q": "Что требуют кондо-башни в Майами перед приходом мастера или доставкой мебели?",
            "a": "Многие башни у океана в Bal Harbour, Sunny Isles Beach и Aventura задают часы работ (часто только будни), требуют бронировать грузовой лифт, вносить имя исполнителя в список на ресепшене, и многие просят у исполнителя сертификат страховки (COI). Узнайте правила для подрядчиков в офисе управляющей компании до того, как кого-то нанимать.",
            "steps": ["Спросите у управляющих: часы работ, правила шума при сверлении, бронь грузового лифта.",
                      "Уточните, нужен ли COI и на кого он должен быть выписан; скажите нам до записи.",
                      "Внесите имена бригады в список на ресепшене и забронируйте лифт на оценочное время.",
                      "Защита пола и лифта; упаковку уносим или относим в мусорную комнату."],
            "note": "Правила у каждого здания свои и меняются; источник истины — письменные правила вашей ассоциации.",
        },
        "uk": {
            "q": "Що вимагають кондо-вежі в Маямі перед приходом майстра чи доставкою меблів?",
            "a": "Багато веж біля океану в Bal Harbour, Sunny Isles Beach та Aventura встановлюють години робіт (часто лише будні), вимагають бронювати вантажний ліфт, вносити ім'я виконавця до списку на ресепшені, і багато хто просить у виконавця сертифікат страховки (COI). Дізнайтеся правила для підрядників в офісі керуючої компанії, перш ніж когось наймати.",
            "steps": ["Запитайте в керуючих: години робіт, правила шуму при свердлінні, бронювання вантажного ліфта.",
                      "Уточніть, чи потрібен COI і на кого він має бути виписаний; скажіть нам до запису.",
                      "Внесіть імена бригади до списку на ресепшені і забронюйте ліфт на орієнтовний час.",
                      "Захист підлоги й ліфта; пакування забираємо або відносимо до сміттєвої кімнати."],
            "note": "Правила в кожної будівлі свої і змінюються; джерело істини — письмові правила вашої асоціації.",
        },
    },
    {
        "slug": "handyman-vs-licensed-pro-florida",
        "updated": "2026-12-29",
        "sources": [("Florida Statutes 489.103", "https://www.flsenate.gov/Laws/Statutes/2026/489.103")],
        "services": ["small-repairs"],
        "en": {
            "q": "Which home jobs need a licensed pro instead of a handyman in Florida?",
            "a": "In Florida, electrical, plumbing, air-conditioning, roofing, structural work and anything that needs a building permit go to a licensed professional. A handyman like Double Duty Crew covers assembly, mounting, hanging, caulking, drywall patches, door and cabinet adjustments, small hardware and heavy lifting, on jobs under $2,500, labor and materials together. A bigger project cannot be split into small jobs to fit.",
            "steps": ["Handyman: furniture assembly, TV and wall mounting, curtain rods and blinds, shelves, art.",
                      "Handyman: drywall patches, re-caulking, sticky doors, hinges, weatherstripping.",
                      "Licensed pro: outlets, switches, fixtures wired into the wall, panels.",
                      "Licensed pro: leaks, pipes, toilets, water heaters, AC repair, roofs, windows, anything structural or permitted."],
            "note": "Not sure which one you need? Text a photo to (754) 231-0767 and we'll tell you honestly.",
        },
        "ru": {
            "q": "Какие работы по дому во Флориде делает лицензированный специалист, а не мастер на час?",
            "a": "Во Флориде электрика, сантехника, кондиционеры, крыши, несущие конструкции и всё, на что нужно разрешение (permit), — это работа лицензированного специалиста. Мастер на час вроде Double Duty Crew берёт сборку, монтаж, навеску, герметик, заделку гипсокартона, регулировку дверей и шкафов, мелкую фурнитуру и тяжёлое — на заказах до $2,500, работа и материалы вместе. Большой проект нельзя разбить на мелкие заказы, чтобы уложиться.",
            "steps": ["Мастер на час: сборка мебели, монтаж ТВ и навеска, карнизы и жалюзи, полки, картины.",
                      "Мастер на час: заделка гипсокартона, герметик, заедающие двери, петли, уплотнители.",
                      "Лицензированный специалист: розетки, выключатели, светильники с подключением в стене, щитки.",
                      "Лицензированный специалист: протечки, трубы, унитазы, бойлеры, ремонт кондиционера, крыши, окна, несущие и разрешительные работы."],
            "note": "Не уверены, кто нужен? Пришлите фото на (754) 231-0767 — скажем честно.",
        },
        "uk": {
            "q": "Які роботи вдома у Флориді робить ліцензований фахівець, а не майстер на годину?",
            "a": "У Флориді електрика, сантехніка, кондиціонери, дахи, несучі конструкції і все, на що потрібен дозвіл (permit), — це робота ліцензованого фахівця. Майстер на годину на кшталт Double Duty Crew бере збирання, монтаж, навішування, герметик, закладання гіпсокартону, регулювання дверей і шаф, дрібну фурнітуру та важке — на замовленнях до $2,500, робота й матеріали разом. Великий проєкт не можна розбити на дрібні замовлення, щоб укластися.",
            "steps": ["Майстер на годину: збирання меблів, монтаж ТВ і навішування, карнизи й жалюзі, полиці, картини.",
                      "Майстер на годину: закладання гіпсокартону, герметик, двері, що заїдають, петлі, ущільнювачі.",
                      "Ліцензований фахівець: розетки, вимикачі, світильники з підключенням у стіні, щитки.",
                      "Ліцензований фахівець: протікання, труби, унітази, бойлери, ремонт кондиціонера, дахи, вікна, несучі та дозвільні роботи."],
            "note": "Не впевнені, хто потрібен? Надішліть фото на (754) 231-0767 — скажемо чесно.",
        },
    },
    {
        "slug": "russian-ukrainian-speaking-handyman-miami",
        "updated": "2026-12-15",
        "services": ["furniture-assembly", "tv-mounting", "small-repairs"],
        "en": {
            "q": "Is there a Russian or Ukrainian speaking handyman in Sunny Isles Beach, Aventura or Hallandale Beach?",
            "a": "Yes. Double Duty Crew is a two-person handyman crew based in Hallandale Beach that speaks English, Russian and Ukrainian with owners, managers and front desks. It serves Sunny Isles Beach, Bal Harbour, Golden Beach, Aventura and the rest of Miami-Dade, Broward and Palm Beach counties, with a flat price per task and a $[MIN] visit minimum.",
            "steps": ["Text or call (754) 231-0767 in English, Russian or Ukrainian.",
                      "Send photos of the job; you get a price and the nearest slot.",
                      "We talk to your building's front desk and manager in English for you.",
                      "Photo report after the job, in your language."],
            "note": "",
        },
        "ru": {
            "q": "Есть ли русскоязычный мастер на час в Sunny Isles Beach, Aventura или Hallandale Beach?",
            "a": "Да. Double Duty Crew — бригада мастеров на час из двух человек с базой в Hallandale Beach, говорим по-русски, по-украински и по-английски с владельцами, управляющими и ресепшеном. Работаем в Sunny Isles Beach, Bal Harbour, Golden Beach, Aventura и по всей юго-восточной Флориде (Miami-Dade, Broward, Palm Beach): фиксированная цена за каждую работу, минимальный выезд $[MIN].",
            "steps": ["Пишите или звоните на (754) 231-0767 по-русски, по-украински или по-английски.",
                      "Пришлите фото задачи — назовём цену и ближайшее окно.",
                      "С ресепшеном и управляющим здания по-английски договоримся сами.",
                      "Фотоотчёт после работы — на вашем языке."],
            "note": "",
        },
        "uk": {
            "q": "Чи є україномовний майстер на годину в Sunny Isles Beach, Aventura або Hallandale Beach?",
            "a": "Так. Double Duty Crew — бригада майстрів на годину з двох людей з базою в Hallandale Beach, говоримо українською, російською та англійською з власниками, керуючими і ресепшеном. Працюємо в Sunny Isles Beach, Bal Harbour, Golden Beach, Aventura і по всій південно-східній Флориді (Miami-Dade, Broward, Palm Beach): фіксована ціна за кожну роботу, мінімальний виїзд $[MIN].",
            "steps": ["Пишіть або телефонуйте на (754) 231-0767 українською, російською чи англійською.",
                      "Надішліть фото завдання — назвемо ціну і найближче вікно.",
                      "З ресепшеном і керуючим будівлі англійською домовимося самі.",
                      "Фотозвіт після роботи — вашою мовою."],
            "note": "",
        },
    },
]

ANSWER_T = {
    "en": {"hub_h": "Straight answers", "hub_p": "Short, factual answers to what condo owners in Bal Harbour, Sunny Isles Beach, Aventura and Hallandale Beach ask us most.",
           "steps": "Step by step", "updated": "Updated", "related": "Related service", "more": "More answers", "hub_title": "Handyman answers for South Florida condo owners"},
    "ru": {"hub_h": "Прямые ответы", "hub_p": "Короткие ответы по фактам на то, что чаще всего спрашивают владельцы кондо в Bal Harbour, Sunny Isles Beach, Aventura и Hallandale Beach.",
           "steps": "По шагам", "updated": "Обновлено", "related": "Услуга", "more": "Другие ответы", "hub_title": "Ответы мастера на час для владельцев кондо в Южной Флориде"},
    "uk": {"hub_h": "Прямі відповіді", "hub_p": "Короткі відповіді по фактах на те, що найчастіше питають власники кондо в Bal Harbour, Sunny Isles Beach, Aventura та Hallandale Beach.",
           "steps": "Покроково", "updated": "Оновлено", "related": "Послуга", "more": "Інші відповіді", "hub_title": "Відповіді майстра на годину для власників кондо в Південній Флориді"},
}

# City x service pages. Only the services people search per city, to avoid thin doorway pages.
CITY_SERVICES = ["tv-mounting", "furniture-assembly"]

CS_T = {
    "tv-mounting": {
        "en": {"h1": "TV mounting in {c}", "title": "TV mounting in {c}, FL — from $[W1], concrete walls | Double Duty Crew",
               "lead": "TV mounting in {c} starts at $[W1] for one TV up to 55 inches on your bracket; 56-65 inches is $[W1L], and concrete or metal studs add $[W1a]. Hiding the cords is $[W1d] for the work (you buy the cover). We are based in Hallandale Beach, {d}.",
               "q1": "How much is TV mounting in {c}?", "a1": "$[W1] for one TV up to 55 inches on your bracket, $[W1L] for 56-65 inches, plus $[W1a] on concrete or metal studs. A second TV in the same visit is $[W1g] off; a soundbar is $[W1c], and hiding the cords is $[W1d] for the work (you buy the cover).",
               "q2": "Can you drill the concrete walls in {c} condos?", "a2": "Yes. We bring a hammer drill and concrete anchors rated for the TV weight, and check for wiring and pipes before drilling."},
        "ru": {"h1": "Повесить телевизор в {c}", "title": "Монтаж ТВ в {c}, FL — от $[W1], бетонные стены | Double Duty Crew",
               "lead": "Монтаж телевизора в {c}: от $[W1] за один ТВ до 55 дюймов на ваш кронштейн, 56–65 дюймов $[W1L], бетон или металлические стойки +$[W1a]. Спрятать провода: $[W1d] за работу (короб покупаете вы). Наша база в Hallandale Beach, {d}.",
               "q1": "Сколько стоит повесить телевизор в {c}?", "a1": "$[W1] за один ТВ до 55 дюймов на ваш кронштейн, 56–65 дюймов $[W1L], бетон или металлические стойки +$[W1a]. Второй ТВ за тот же приезд на $[W1g] дешевле; саундбар $[W1c], спрятать провода $[W1d] за работу (короб ваш).",
               "q2": "Сверлите бетонные стены в кондо {c}?", "a2": "Да. Привозим перфоратор и анкеры по бетону под вес телевизора, перед сверлением проверяем стену на проводку и трубы."},
        "uk": {"h1": "Повісити телевізор у {c}", "title": "Монтаж ТВ у {c}, FL — від $[W1], бетонні стіни | Double Duty Crew",
               "lead": "Монтаж телевізора в {c}: від $[W1] за один ТВ до 55 дюймів на ваш кронштейн, 56–65 дюймів $[W1L], бетон або металеві стійки +$[W1a]. Сховати дроти: $[W1d] за роботу (короб купуєте ви). Наша база в Hallandale Beach, {d}.",
               "q1": "Скільки коштує повісити телевізор у {c}?", "a1": "$[W1] за один ТВ до 55 дюймів на ваш кронштейн, 56–65 дюймів $[W1L], бетон або металеві стійки +$[W1a]. Другий ТВ за той самий приїзд на $[W1g] дешевше; саундбар $[W1c], сховати дроти $[W1d] за роботу (короб ваш).",
               "q2": "Свердлите бетонні стіни в кондо {c}?", "a2": "Так. Привозимо перфоратор і анкери по бетону під вагу телевізора, перед свердлінням перевіряємо стіну на проводку і труби."},
    },
    "furniture-assembly": {
        "en": {"h1": "Furniture assembly in {c}", "title": "Furniture assembly in {c}, FL — IKEA, Wayfair, flat prices | Double Duty Crew",
               "lead": "Furniture assembly in {c} is priced by the model: bed frame up to queen from $[A1], dresser from $[A3], IKEA PAX from $[A4] per section. King bed frame from $[A1k], desk from $[A5]; the visit minimum with furniture is $[MINF]. We assemble IKEA, Wayfair, Amazon, beds, wardrobes, cribs and patio sets. We are based in Hallandale Beach, {d}.",
               "q1": "How much is furniture assembly in {c}?", "a1": "It depends on the model: bed frame up to queen from $[A1] (king from $[A1k]), dresser from $[A3], desk or table from $[A5], nightstand from $[A3n], PAX from $[A4] per section. Three or four pieces in one visit: 5% off the assembly; five or more: 10% off. The visit minimum with furniture is $[MINF]. A photo of the box label gets you the firm price before we come.",
               "q2": "Do you take the boxes away?", "a2": "Yes. Packaging is broken down and taken to your building's trash room or curb."},
        "ru": {"h1": "Сборка мебели в {c}", "title": "Сборка мебели в {c}, FL — IKEA, Wayfair, цена за предмет | Double Duty Crew",
               "lead": "Цена сборки мебели в {c} зависит от модели: каркас кровати до queen от $[A1], комод от $[A3], IKEA PAX от $[A4] за секцию. Кровать king от $[A1k], стол от $[A5]; минимальный выезд с мебелью $[MINF]. Собираем IKEA, Wayfair, Amazon, кровати, шкафы, кроватки, мебель для балкона. Наша база в Hallandale Beach, {d}.",
               "q1": "Сколько стоит сборка мебели в {c}?", "a1": "Зависит от модели: каркас кровати до queen от $[A1] (king от $[A1k]), комод от $[A3], стол от $[A5], тумбочка от $[A3n], PAX от $[A4] за секцию. Три-четыре предмета за один выезд: скидка 5% на сборку, от пяти предметов 10%. Минимальный выезд с мебелью $[MINF]. Точную цену называем до приезда по фото этикетки на коробке.",
               "q2": "Коробки заберёте?", "a2": "Да. Упаковку разбираем и относим в мусорную комнату здания или к обочине."},
        "uk": {"h1": "Збирання меблів у {c}", "title": "Збирання меблів у {c}, FL — IKEA, Wayfair, ціна за предмет | Double Duty Crew",
               "lead": "Ціна збирання меблів у {c} залежить від моделі: каркас ліжка до queen від $[A1], комод від $[A3], IKEA PAX від $[A4] за секцію. Ліжко king від $[A1k], стіл від $[A5]; мінімальний виїзд із меблями $[MINF]. Збираємо IKEA, Wayfair, Amazon, ліжка, шафи, ліжечка, меблі для балкона. Наша база в Hallandale Beach, {d}.",
               "q1": "Скільки коштує збирання меблів у {c}?", "a1": "Залежить від моделі: каркас ліжка до queen від $[A1] (king від $[A1k]), комод від $[A3], стіл від $[A5], тумбочка від $[A3n], PAX від $[A4] за секцію. Три-чотири предмети за один виїзд: знижка 5% на збирання, від п’яти предметів 10%. Мінімальний виїзд із меблями $[MINF]. Точну ціну називаємо до приїзду за фото етикетки на коробці.",
               "q2": "Коробки заберете?", "a2": "Так. Пакування розбираємо і відносимо до сміттєвої кімнати будівлі або до узбіччя."},
    },
}

# Distance phrase from our base, per city and language (approximate driving distance).
DIST = {
    "sunny-isles-beach": {"en": "about 10 minutes away", "ru": "примерно в 10 минутах", "uk": "приблизно за 10 хвилин"},
    "bal-harbour": {"en": "about 15 minutes away", "ru": "примерно в 15 минутах", "uk": "приблизно за 15 хвилин"},
    "aventura": {"en": "the city next door", "ru": "это соседний город", "uk": "це сусіднє місто"},
    "golden-beach": {"en": "about 5 minutes away", "ru": "примерно в 5 минутах", "uk": "приблизно за 5 хвилин"},
    "hallandale-beach": {"en": "right here", "ru": "прямо здесь", "uk": "просто тут"},
}

# ---- Spanish (es). Hablamos inglés, ruso y ucraniano: never claim we speak Spanish. ----
_ES = {
    "mount-tv-concrete-wall-condo": {
        "q": "¿Se puede montar un TV en una pared de concreto en un condominio de Florida?",
        "a": "Sí. En una pared de concreto un TV queda muy firme con un rotomartillo y anclajes para concreto, siempre que el edificio permita perforar allí. En las torres del sur de Florida las paredes exteriores suelen ser de concreto o bloque, y las que separan los cuartos suelen ser de drywall con montantes metálicos, que llevan otros anclajes. Double Duty Crew monta un TV de hasta 55 pulgadas en su soporte desde $[W1] y de 56 a 65 pulgadas desde $[W1L]; concreto, bloque o montantes metálicos suman $[W1a].",
        "steps": ["Díganos el tamaño del TV, el tipo de soporte (fijo, inclinable o articulado) y envíe una foto de la pared.",
                  "¿No sabe de qué es la pared? La guía de anclaje de IKEA da dos pruebas rápidas. Si una chincheta entra con facilidad, lo más probable es que sea drywall. Dé unos golpes: una pared con montantes suele sonar hueca y una maciza no. Así no se distingue el concreto colado del bloque, y el bloque puede ser hueco o relleno. Importa: para su soporte BLT4, SANUS pide concreto macizo de al menos 8 pulgadas (20 cm) de espesor o bloque de al menos 8 x 8 x 16 pulgadas (20 x 20 x 41 cm). Un agujero de prueba pequeño en un lugar oculto suele mostrar más. Antes de perforar revisamos si hay cables o tuberías ocultos.",
                  "Perforamos con rotomartillo y colocamos tornillos o anclajes para concreto según el peso del TV y del soporte. La pared importa tanto como los anclajes. Para uno de sus soportes grandes, SANUS pide una pared que aguante cinco veces el peso del TV y el soporte juntos, y advierte que el drywall solo no basta.",
                  "Nivelamos el TV, ordenamos los cables en una canaleta pintable y aspiramos el polvo.",
                  "Antes de la visita, pregunte en su edificio en qué horario se puede perforar, en qué paredes no se permite y si piden un certificado de seguro (COI)."],
        "note": "Reubicar un tomacorriente o pasar electricidad por dentro de la pared es trabajo de un electricista con licencia; no lo hacemos."},
    "tv-mounting-cost-sunny-isles-aventura": {
        "q": "¿Cuánto cuesta montar un TV en Sunny Isles Beach, Aventura y Hallandale Beach?",
        "a": "En Double Duty Crew, montar un TV de hasta 55 pulgadas en su soporte cuesta $[W1] en drywall con montantes de madera, y de 56 a 65 pulgadas $[W1L]; en concreto, bloque o montantes metálicos se suman $[W1a]. Ocultar los cables en una canaleta cuesta $[W1d] por el trabajo y usted compra la canaleta; la barra de sonido $[W1c] y un segundo TV en la misma visita tiene $[W1g] de descuento. Los TV de 66 a 85 pulgadas cuestan $[W2].",
        "steps": ["El precio depende del tamaño del TV, el tipo de pared y el soporte (el articulado toma más tiempo).",
                  "Un segundo TV en la misma visita cuesta menos que otro viaje.",
                  "El soporte lo compra usted: le enviamos un enlace al adecuado o instalamos el suyo.",
                  "Envíe una foto de la pared y el modelo del TV al (754) 231-0767 y le damos un precio fijo antes de ir."],
        "note": "Pasar cables o electricidad por dentro de la pared es trabajo eléctrico y no forma parte de nuestro servicio."},
    "hide-tv-wires-condo": {
        "q": "¿Un handyman puede esconder los cables del TV en la pared de un condominio?",
        "a": "Sí, sobre la pared, no por dentro. En una pared de concreto los cables van en una canaleta delgada y pintable sobre la superficie, porque el concreto macizo no tiene un hueco por donde pasarlos. Un handyman lo hace en la misma visita que el TV; en Double Duty Crew el trabajo cuesta $[W1d] y usted compra la canaleta. Abrir la pared para pasar cables o electricidad por dentro, o agregar un tomacorriente detrás del TV, es trabajo eléctrico que requiere un electricista con licencia y, en un condominio, normalmente también la aprobación de la asociación.",
        "steps": ["Canaleta: un canal delgado del TV al tomacorriente, pintado del color de la pared.",
                  "El cable HDMI del propio televisor puede ir en la misma canaleta; el cable de corriente nunca va dentro de la pared.",
                  "Un mueble o repisa debajo del TV puede ocultar el resto.",
                  "Si quiere un tomacorriente detrás del TV, primero un electricista con licencia; después montamos el TV.",
                  "No abra un canal en el concreto del condominio por su cuenta: puede haber acero, tuberías o cables, y la pared puede ser del edificio."],
        "note": "Double Duty Crew solo instala canaletas sobre la pared y no hace trabajo eléctrico."},
    "ikea-pax-assembly-time": {
        "q": "¿Cuánto tiempo toma armar un clóset IKEA PAX o una cama IKEA?",
        "a": "Para un armador con experiencia, una cama IKEA suele tomar de 1 a 2 horas y la estructura de un clóset PAX con puertas de 2 a 4 horas, más si lleva muchos cajones y accesorios interiores. Double Duty Crew cotiza el armado según el modelo: base de cama hasta queen desde $[A1] (king desde $[A1k]), PAX desde $[A4] por sección, visita mínima con muebles de $[MINF]. Fijar un PAX a la pared está incluido en su precio; los demás muebles altos se anclan por $[S1] cada uno.",
        "steps": ["Envíe la lista del pedido de IKEA o una foto de las cajas; le damos el total antes de ir.",
                  "IKEA vende ahora una estructura PAX que se arma de pie y se fija a la pared con su propio riel. La alta necesita un techo de al menos 93 1/4 pulgadas (237 cm), o 94 1/2 (240 cm) con puertas corredizas; la baja, 79 1/2 u 80 3/4 pulgadas (202 o 205 cm). La PAX anterior también se podía armar en el piso, pero la de 236 cm necesita entonces al menos 244 cm de techo para levantarla. ¿No sabe cuál tiene? Envíe una foto de la etiqueta de la caja. Con luces encima hace falta más. Entre dos es más rápido en ambos casos.",
                  "Los muebles altos se anclan a la pared contra vuelcos. IKEA considera el vuelco de muebles uno de los problemas de seguridad más serios del hogar, y su guía elige la fijación según la pared: tornillo en montante de madera, taco en drywall sin montante o en mampostería maciza, anclaje basculante en pared hueca. En concreto usamos anclajes para concreto.",
                  "Las cajas y el embalaje se desarman y se llevan al cuarto de basura del edificio."],
        "note": ""},
    "close-condo-for-summer-checklist": {
        "q": "¿Cómo cierro mi condominio del sur de Florida para el verano? (lista para snowbirds)",
        "a": "Antes de dejar un condominio del sur de Florida para el verano: cierre la llave principal del agua (no si la unidad tiene rociadores contra incendios), deje el aire acondicionado controlando la humedad en lugar de apagarlo, vacíe la nevera y, si la apaga, deje las puertas entreabiertas, entre los muebles del balcón, desenchufe los electrónicos y acuerde quién revisará la unidad después de las tormentas. Double Duty Crew hace la visita de cierre desde $[H3] con reporte de fotos.",
        "steps": ["Agua: cierre la llave principal, salvo que su unidad tenga rociadores contra incendios. En ese caso déjela abierta y cierre las llaves de la lavadora, el lavavajillas, los lavamanos, el fregadero y los inodoros. Máquina de hielo apagada, calentador según las reglas del edificio.",
                  "Aire: filtro nuevo y el aire acondicionado encendido, no apagado. La lista de FPL para ausencias indica 77 °F en un condominio o apartamento con termostato no programable; para ausencias de meses, su experta en energía indica 78–82 °F y humedad por debajo del 60%.",
                  "Cocina: nevera vacía y limpia, o funcionando sin nada perecedero.",
                  "Balcón: muebles, plantas y todo lo suelto adentro antes de la temporada de huracanes, menos el cilindro de propano: nunca se guarda en un lugar cerrado.",
                  "Electrónicos desenchufados, ventanas y puertas cerradas con llave, fotos de cada cuarto para sus registros.",
                  "Deje una llave y un contacto en recepción o con su administrador para revisiones tras tormentas. FPL recomienda que alguien revise la vivienda cada dos semanas."],
        "note": "Los problemas de aire acondicionado, plomería o electricidad que encontremos van en el reporte de fotos para un profesional con licencia; no los reparamos."},
    "condo-balcony-hurricane-prep": {
        "q": "¿Cómo preparo el balcón de un condominio para un huracán en Miami-Dade o Broward?",
        "a": "Saque del balcón todo lo que el viento pueda levantar: muebles, macetas, la parrilla, decoración y cojines. No meta el cilindro de propano en casa: una fuga en un lugar cerrado puede causar un incendio o una explosión. Cierre y trabe las puertas corredizas, baje las persianas, aleje los objetos de valor del vidrio y siga las instrucciones de su edificio sobre contraventanas y evacuación. Si usted está fuera, Double Duty Crew hace la preparación y le envía fotos, desde $[H3].",
        "steps": ["Balcón completamente vacío; las macetas pesadas las entran dos personas. El cilindro de propano se desconecta de la parrilla y no se guarda ni en el condominio, ni en la bodega, ni en el garaje: antes de la tormenta pregunte a la administración o a un distribuidor de propano dónde dejarlo. Cuándo: una vigilancia (watch) significa que los vientos de huracán son posibles; un aviso (warning), que se esperan. Se emiten 48 y 36 horas antes de los vientos de tormenta tropical, y cuando estos empiezan ya es difícil prepararse. El Servicio Meteorológico Nacional recomienda prepararse para guardar adentro los muebles y objetos sueltos desde que se emite la vigilancia.",
                  "Puertas corredizas trabadas, toallas en los rieles por donde entra agua.",
                  "Contraventanas o paneles: las reglas del edificio deciden quién los instala; ayudamos con los que se colocan sin herramientas, siguiendo las instrucciones del edificio.",
                  "Ponemos la nevera en frío, desenchufamos los electrónicos y le enviamos fotos de cada cuarto.",
                  "Después de la tormenta: recorrido con fotos de todo lo que necesite un profesional con licencia."],
        "note": "No hacemos techos, cambio de ventanas, trabajo eléctrico ni estructural."},
    "condo-building-rules-handyman": {
        "q": "¿Qué exigen los edificios de condominios en Miami antes de un handyman o una entrega de muebles?",
        "a": "Muchas torres frente al mar en Bal Harbour, Sunny Isles Beach y Aventura fijan horarios de trabajo (a menudo solo días de semana), exigen reservar el ascensor de servicio, piden el nombre del proveedor en una lista de recepción, y muchas piden a los proveedores un certificado de seguro (COI). Pregunte a la administración sus reglas para proveedores antes de contratar a nadie.",
        "steps": ["Pregunte a la administración: horario permitido, reglas de ruido para perforar, reserva del ascensor de servicio.",
                  "Pregunte si los proveedores necesitan un COI y a nombre de quién; díganoslo antes de reservar.",
                  "Ponga el nombre del equipo en la lista de recepción y reserve el ascensor por las horas estimadas.",
                  "Pisos y ascensor protegidos; el embalaje se va con el equipo o al cuarto de basura."],
        "note": "Las reglas cambian según el edificio; las reglas escritas de su asociación son la fuente oficial."},
    "handyman-vs-licensed-pro-florida": {
        "q": "¿Qué trabajos de la casa necesitan un profesional con licencia y no un handyman en Florida?",
        "a": "En Florida, los trabajos eléctricos, de plomería, aire acondicionado, techos, estructurales y todo lo que requiera permiso de construcción son para un profesional con licencia. Un handyman como Double Duty Crew se encarga de armado, montaje, colgar cosas, sellador, parches de drywall, ajustes de puertas y gabinetes, herrajes pequeños y objetos pesados, en trabajos de menos de $2,500, mano de obra y materiales juntos. Un proyecto más grande no se puede dividir en trabajos pequeños para entrar en ese límite.",
        "steps": ["Handyman: armado de muebles, montaje de TV y en pared, barras de cortina y persianas, repisas, cuadros.",
                  "Handyman: reparación de drywall, sellador nuevo, puertas que se traban, bisagras, burletes.",
                  "Profesional con licencia: tomacorrientes, interruptores, lámparas conectadas dentro de la pared, paneles.",
                  "Profesional con licencia: fugas, tuberías, inodoros, calentadores de agua, reparación de aire acondicionado, techos, ventanas, todo lo estructural o con permiso."],
        "note": "¿No sabe cuál necesita? Envíe una foto al (754) 231-0767 y le decimos honestamente."},
    "russian-ukrainian-speaking-handyman-miami": {
        "q": "¿Hay un handyman que hable ruso o ucraniano en Sunny Isles Beach, Aventura o Hallandale Beach?",
        "a": "Sí. Double Duty Crew es un equipo de dos handymen con base en Hallandale Beach que habla inglés, ruso y ucraniano con dueños, administradores y recepciones. Atiende Sunny Isles Beach, Bal Harbour, Golden Beach, Aventura y el resto de los condados de Miami-Dade, Broward y Palm Beach, con precio fijo por tarea y una visita mínima de $[MIN].",
        "steps": ["Escriba o llame al (754) 231-0767 en inglés, ruso o ucraniano.",
                  "Envíe fotos del trabajo; recibe precio y el horario más cercano.",
                  "Nosotros hablamos en inglés con la recepción y el administrador de su edificio.",
                  "Reporte con fotos después del trabajo."],
        "note": ""},
}
for _a in ANSWERS:
    _a["es"] = _ES[_a["slug"]]

ANSWER_T["es"] = {"hub_h": "Respuestas directas", "hub_p": "Respuestas cortas y con datos a lo que más nos preguntan los dueños de condominios en Bal Harbour, Sunny Isles Beach, Aventura y Hallandale Beach.",
                  "steps": "Paso a paso", "updated": "Actualizado", "related": "Servicio relacionado", "more": "Más respuestas", "hub_title": "Respuestas de handyman para dueños de condominios en el sur de Florida"}

CS_T["tv-mounting"]["es"] = {"h1": "Montaje de TV en {c}", "title": "Montaje de TV en {c}, FL — desde $[W1], paredes de concreto | Double Duty Crew",
    "lead": "El montaje de TV en {c} cuesta desde $[W1] por un TV de hasta 55 pulgadas en su soporte; concreto o montantes metálicos suman $[W1a]. De 56 a 65 pulgadas son $[W1L]; ocultar los cables cuesta $[W1d] por el trabajo (la canaleta la compra usted). Nuestra base está en Hallandale Beach, {d}.",
    "q1": "¿Cuánto cuesta montar un TV en {c}?", "a1": "$[W1] por un TV de hasta 55 pulgadas en su soporte, $[W1L] de 56 a 65 pulgadas, más $[W1a] en concreto o montantes metálicos. Un segundo TV en la misma visita tiene $[W1g] de descuento; la barra de sonido cuesta $[W1c] y ocultar los cables, $[W1d] por el trabajo (la canaleta la compra usted).",
    "q2": "¿Pueden perforar las paredes de concreto de los condominios de {c}?", "a2": "Sí. Traemos rotomartillo y anclajes para concreto según el peso del TV, y revisamos cables y tuberías antes de perforar."}
CS_T["furniture-assembly"]["es"] = {"h1": "Armado de muebles en {c}", "title": "Armado de muebles en {c}, FL — IKEA, Wayfair, precio fijo | Double Duty Crew",
    "lead": "El armado de muebles en {c} se cotiza por modelo: base de cama hasta queen desde $[A1], cómoda desde $[A3], IKEA PAX desde $[A4] por sección. Base king desde $[A1k], escritorio desde $[A5]; la visita mínima con muebles es de $[MINF]. Armamos IKEA, Wayfair, Amazon, camas, clósets, cunas y muebles de patio. Nuestra base está en Hallandale Beach, {d}.",
    "q1": "¿Cuánto cuesta armar muebles en {c}?", "a1": "Depende del modelo: base de cama hasta queen desde $[A1] (king desde $[A1k]), cómoda desde $[A3], escritorio o mesa desde $[A5], mesa de noche desde $[A3n], PAX desde $[A4] por sección. Tres o cuatro piezas en una visita: 5% de descuento en el armado; cinco o más: 10%. La visita mínima con muebles es de $[MINF]. Con una foto de la etiqueta de la caja le damos el precio final antes de ir.",
    "q2": "¿Se llevan las cajas?", "a2": "Sí. Desarmamos el embalaje y lo llevamos al cuarto de basura del edificio o a la acera."}
for _slug, _d in {"sunny-isles-beach": "a unos 10 minutos", "bal-harbour": "a unos 15 minutos", "aventura": "la ciudad vecina",
                  "golden-beach": "a unos 5 minutos", "hallandale-beach": "aquí mismo"}.items():
    DIST[_slug]["es"] = _d

# ---- Batch 2 (2026-12-22): more answers and city pages; files geo_answers2.py, geo_areas.py ----
from geo_answers2 import ANSWERS2  # noqa: E402
from geo_answers3 import ANSWERS3  # noqa: E402
from geo_areas import EXTRA_DIST  # noqa: E402

ANSWERS += ANSWERS2 + ANSWERS3
DIST.update(EXTRA_DIST)

# ---- 2026-12-24: fewer city x service pages (Google scaled-content guidance). Only cities with real
# demand keep their own TV / furniture pages; the rest point to the city page (stub redirects in build.py).
# Towns of single-family homes only: the city pages must not speak of condos there.
HOUSE_TOWNS = {"golden-beach"}
CS_Q2_HOUSES = {"en": "Can you drill the concrete walls in {c} houses?", "ru": "Сверлите бетонные стены в домах {c}?",
                "uk": "Свердлите бетонні стіни в будинках {c}?", "es": "¿Pueden perforar las paredes de concreto de las casas de {c}?"}
# Furniture assembly there: no building trash room. lang -> (old "do" line, new line, answer to the boxes question)
CS_HOUSES_FURNITURE = {
    "en": ("Packaging broken down and taken to your building's trash room", "Packaging broken down and left with your bins", "Yes. Packaging is broken down and left with your bins or at the curb, as you prefer."),
    "ru": ("Упаковку разбираем и относим в мусорную комнату здания", "Упаковку разбираем и складываем у ваших мусорных баков", "Да. Упаковку разбираем и складываем у ваших мусорных баков или у обочины, как вам удобнее."),
    "uk": ("Пакування розбираємо і відносимо у сміттєву кімнату будівлі", "Пакування розбираємо і складаємо біля ваших сміттєвих баків", "Так. Пакування розбираємо і складаємо біля ваших сміттєвих баків або біля узбіччя, як вам зручніше."),
    "es": ("Desarmamos el embalaje y lo llevamos al cuarto de basura del edificio", "Desarmamos el embalaje y lo dejamos junto a sus botes de basura", "Sí. Desarmamos el embalaje y lo dejamos junto a sus botes de basura o en la acera, como usted prefiera."),
}
CS_CITIES = ["sunny-isles-beach", "bal-harbour", "aventura", "golden-beach", "hallandale-beach",
             "miami-beach", "fort-lauderdale", "hollywood"]

from geo_tv import TV_HUB, TV_ARTICLES  # noqa: E402
