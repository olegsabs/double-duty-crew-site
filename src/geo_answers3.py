"""Third batch of answer pages (GEO loop). Same format as geo_answers2.

Prices must match handyman/fixed-price-menu.md (menu v2). Same wording rules as geo.py.
"""

ANSWERS3 = [
    # 1. Drywall hole patch (R3)
    {
        "slug": "drywall-hole-patch-cost-condo",
        "updated": "2026-12-29",
        "sources": [("Gypsum Association, GA-225", "https://gypsumpublications.com/product/repair-of-fire-resistance-rated-gypsum-panel-product-systems-ga-225-2025-pdf-download/")],
        "services": ["small-repairs"],
        "en": {
            "title": "Drywall hole repair cost in a South Florida condo",
            "desc": "A drywall hole up to 6 inches: $[R3] without paint, touch-up with your paint +$[R3paint]. Bigger holes are priced by photo. Shared wall? Ask the building.",
            "q": "How much does it cost to patch a hole in drywall?",
            "a": "Double Duty Crew patches a drywall hole up to 6 inches for $[R3], without paint. If you have the wall paint, a touch-up with your paint is +$[R3paint]. Bigger holes are priced by photo, and we do not paint whole walls or rooms.",
            "steps": ["Send a photo of the hole with a tape measure or a coin next to it for scale.",
                      "We cut the damaged edges clean and back the hole so the patch has something solid to hold. A wall shared with a neighbor or the hallway may be fire-rated, and such a wall has to be restored to its original rating. If your hole is there, ask the building first.",
                      "We apply joint compound in thin coats, let each coat dry, and sand it smooth with the wall.",
                      "If you give us the leftover paint, we touch up the patch for +$[R3paint]; otherwise the patch is left ready for your painter.",
                      "You pay after the job, and repairs have a 90-day guarantee."],
            "note": "Water stains or soft drywall can mean a leak behind the wall; that needs the building or a licensed plumber first.",
        },
        "ru": {
            "title": "Сколько стоит заделать дыру в гипсокартоне",
            "desc": "Дыра в гипсокартоне до 6 дюймов (15 см): $[R3] без покраски, подкрасить вашей краской +$[R3paint]. Дыры больше считаем по фото.",
            "q": "Сколько стоит заделать дыру в гипсокартоне?",
            "a": "Double Duty Crew заделывает дыру в гипсокартоне до 6 дюймов (около 15 см) за $[R3], без покраски. Если у вас есть краска от стены, подкраска вашей краской +$[R3paint]. Дыры больше считаются по фото, а целые стены и комнаты мы не красим.",
            "steps": ["Пришлите фото дыры и положите рядом рулетку или монету для масштаба.",
                      "Ровно обрезаем повреждённые края и ставим подложку, чтобы заплатке было за что держаться. Стена между вами и соседями или коридором может быть противопожарной, и ей нужно вернуть исходную огнестойкость. Если дыра в такой стене, сначала спросите управляющую компанию.",
                      "Наносим шпаклёвку тонкими слоями, даём каждому высохнуть и шлифуем вровень со стеной.",
                      "Если оставите краску, подкрашиваем заплатку за +$[R3paint]; если нет, место готово под покраску вашим маляром.",
                      "Оплата после работы, на ремонт гарантия 90 дней."],
            "note": "Пятна от воды или мягкий гипсокартон могут означать протечку за стеной; сначала нужен управляющий здания или лицензированный сантехник.",
        },
        "uk": {
            "title": "Скільки коштує закласти дірку в гіпсокартоні",
            "desc": "Дірка в гіпсокартоні до 6 дюймів (15 см): $[R3] без фарбування, підфарбувати вашою фарбою +$[R3paint]. Більші дірки рахуємо за фото.",
            "q": "Скільки коштує закласти дірку в гіпсокартоні?",
            "a": "Double Duty Crew закладає дірку в гіпсокартоні до 6 дюймів (близько 15 см) за $[R3], без фарбування. Якщо у вас лишилася фарба, якою фарбували стіну, підфарбування вашою фарбою +$[R3paint]. Більші дірки рахуються за фото, а цілі стіни й кімнати ми не фарбуємо.",
            "steps": ["Надішліть фото дірки, поруч рулетка або монета для масштабу.",
                      "Рівно обрізаємо пошкоджені краї та ставимо підкладку, щоб латці було за що триматися. Стіна між вами й сусідами або коридором може бути протипожежною, і їй треба повернути початкову вогнестійкість. Якщо дірка в такій стіні, спершу запитайте управителя будинку.",
                      "Наносимо шпаклівку тонкими шарами, даємо кожному висохнути й шліфуємо врівень зі стіною.",
                      "Якщо залишите фарбу, підфарбовуємо латку за +$[R3paint]; якщо ні, місце готове під фарбування вашим малярем.",
                      "Оплата після роботи, на ремонт гарантія 90 днів."],
            "note": "Плями від води або м'який гіпсокартон можуть означати протікання за стіною; спершу потрібен керуючий будівлі або ліцензований сантехнік.",
        },
        "es": {
            "title": "¿Cuánto cuesta reparar un hueco en drywall?",
            "desc": "Hueco en drywall de hasta 6 pulgadas: $[R3] sin pintura, retoque con su pintura +$[R3paint]. Los más grandes se cotizan por foto.",
            "q": "¿Cuánto cuesta reparar un hueco en la pared de drywall?",
            "a": "Double Duty Crew repara un hueco de hasta 6 pulgadas en drywall por $[R3], sin pintura. Si usted tiene la pintura de la pared, el retoque con su pintura cuesta +$[R3paint]. Los huecos más grandes se cotizan por foto, y no pintamos paredes ni cuartos completos.",
            "steps": ["Envíe una foto del hueco con una cinta métrica o una moneda al lado para ver el tamaño.",
                      "Recortamos los bordes dañados y ponemos un respaldo para que el parche tenga dónde sujetarse. Una pared compartida con el vecino o el pasillo puede ser resistente al fuego, y hay que devolverle su resistencia original. Si el hueco está ahí, consulte primero con el edificio.",
                      "Aplicamos compuesto para juntas en capas delgadas, dejamos secar cada capa y lijamos hasta que quede al ras de la pared.",
                      "Si le quedó pintura de esa pared, retocamos el parche por +$[R3paint]; si no, queda listo para que lo pinte su pintor.",
                      "Paga después del trabajo, y las reparaciones tienen 90 días de garantía."],
            "note": "Manchas de agua o drywall blando pueden indicar una fuga detrás de la pared; primero debe revisarlo la administración del edificio o un plomero con licencia.",
        },
    },
    # 2. Door rubs or won't latch (R5, R1)
    {
        "slug": "door-sticks-wont-latch-fix",
        "updated": "2026-12-29",
        "sources": [("Steel Door Institute", "https://steeldoor.org/common-field-issues-fire-doors-frames/")],
        "services": ["small-repairs"],
        "en": {
            "q": "My door rubs or won't latch. Can a handyman fix it, and what does it cost?",
            "a": "Yes: Double Duty Crew adjusts a door that rubs or does not latch for $[R5]. If a part needs replacing, a small fix such as a hinge, a handle or a door closer is $[R1], and each extra fix in the same visit is $[R1x]. The visit minimum is $[MIN], so a single adjustment is billed as $[MIN] unless it is part of a bigger order.",
            "steps": ["Send a short video of the door closing and a photo of the latch side and the hinges.",
                      "We tighten loose hinge screws and, where the screw holes are stripped, set longer screws into the frame.",
                      "We adjust the strike plate so the latch catches cleanly, without slamming the door.",
                      "If a hinge, handle or door closer is broken, we tell you the price before replacing it with the part you have or one you approve.",
                      "You pay after the job, and repairs have a 90-day guarantee."],
            "note": "A swollen or warped door that needs planing may need the building's approval first. A fire-rated entry door is stricter: a change beyond what the fire-door standard allows has to go to the lab that certified the door.",
        },
        "ru": {
            "q": "Дверь трётся или не защёлкивается. Может ли мастер это починить и сколько это стоит?",
            "a": "Да: Double Duty Crew регулирует дверь, которая трётся или не защёлкивается, за $[R5]. Если нужно заменить деталь, мелкий ремонт вроде петли, ручки или доводчика стоит $[R1], и каждый следующий в тот же приезд — $[R1x]. Минимальный выезд $[MIN], поэтому одна регулировка без других работ стоит $[MIN].",
            "steps": ["Пришлите короткое видео, как закрывается дверь, и фото стороны с защёлкой и петель.",
                      "Подтягиваем петли, а где резьба сорвана, ставим более длинные шурупы в коробку.",
                      "Регулируем ответную планку, чтобы защёлка срабатывала чётко, без хлопка дверью.",
                      "Если петля, ручка или доводчик сломаны, называем цену заранее и ставим вашу деталь или ту, что вы одобрите.",
                      "Оплата после работы, на ремонт гарантия 90 дней."],
            "note": "Если разбухшую или покоробленную дверь нужно строгать, работу, возможно, придётся сначала согласовать с управляющим. С противопожарной входной дверью строже: изменения сверх стандарта решает лаборатория, которая сертифицировала дверь.",
        },
        "uk": {
            "q": "Двері труться або не зачиняються на клямку. Чи може майстер це полагодити і скільки це коштує?",
            "a": "Так: Double Duty Crew регулює двері, що труться або не зачиняються, за $[R5]. Якщо треба замінити деталь, дрібний ремонт на кшталт завіси, ручки чи дотягувача коштує $[R1], а кожен наступний за той самий приїзд — $[R1x]. Мінімальний виїзд $[MIN], тож одне регулювання без інших робіт коштує $[MIN].",
            "steps": ["Надішліть коротке відео, як зачиняються двері, і фото боку з клямкою та завіс.",
                      "Підтягуємо завіси, а де різьба зірвана, ставимо довші шурупи в коробку.",
                      "Регулюємо відповідну планку, щоб клямка спрацьовувала чітко, без грюкання дверима.",
                      "Якщо завіса, ручка чи дотягувач зламані, називаємо ціну заздалегідь і ставимо вашу деталь або ту, яку ви погодите.",
                      "Оплата після роботи, на ремонт гарантія 90 днів."],
            "note": "Якщо набряклі чи покороблені двері треба стругати, роботу, можливо, доведеться спершу погодити з управителем. З протипожежними вхідними дверима суворіше: зміни понад стандарт вирішує лабораторія, яка сертифікувала двері.",
        },
        "es": {
            "q": "Mi puerta roza o no cierra bien. ¿Un handyman la puede arreglar y cuánto cuesta?",
            "a": "Sí: Double Duty Crew ajusta una puerta que roza o no engancha por $[R5]. Si hay que cambiar una pieza, un arreglo pequeño como una bisagra, una manija o un cierrapuertas cuesta $[R1], y cada arreglo adicional en la misma visita, $[R1x]. La visita mínima es $[MIN], así que un solo ajuste sin otros trabajos se cobra $[MIN].",
            "steps": ["Envíe un video corto de la puerta al cerrarse y una foto del lado del pestillo y de las bisagras.",
                      "Apretamos los tornillos flojos de las bisagras y, donde los agujeros ya no agarran, ponemos tornillos más largos en el marco.",
                      "Ajustamos la placa del cerradero para que el pestillo enganche bien, sin tener que dar un portazo.",
                      "Si una bisagra, manija o cierrapuertas está roto, le damos el precio antes de cambiarlo por el repuesto que usted ya tenga o por uno que usted apruebe.",
                      "Paga después del trabajo, y las reparaciones tienen 90 días de garantía."],
            "note": "Una puerta hinchada o torcida que hay que cepillar puede requerir primero la aprobación del edificio. Una puerta de entrada cortafuego tiene requisitos más estrictos: un cambio que la norma no permite debe consultarse con el laboratorio que certificó la puerta.",
        },
    },
    # 3. Lock swap / smart lock (R2, R2S), all three counties since 2026-12-29
    {
        "slug": "replace-door-lock-florida-handyman",
        "updated": "2026-12-29",
        "services": ["small-repairs"],
        "en": {
            "q": "Can a handyman replace a door lock or install a smart lock in Florida?",
            "a": "Yes, Double Duty Crew does this in Miami-Dade, Broward and Palm Beach counties. We swap your lock for a like-for-like lock you supply for $[R2], and install your battery smart lock in the existing deadbolt holes, with no drilling, for $[R2S]. We never rekey locks; for rekeying or a lockout, call a locksmith.",
            "steps": ["Tell us the city and send a photo of the door edge and both sides of the current lock.",
                      "Buy the new lock or smart lock yourself; check that it fits the existing holes and the door thickness.",
                      "We remove the old lock and fit the new one in the same holes, without drilling or cutting the door.",
                      "For a smart lock we put in the batteries, check the bolt throws freely, and you pair it with your phone app.",
                      "The visit minimum is $[MIN], so a single lock is billed as $[MIN] unless it is part of a bigger order; you pay after the job."],
            "note": "No rekeying and no drilling new holes. A condo may require that the building keeps a key or code, and a door to a shared hallway may be a fire door with its own lock rules; check with the association before you buy.",
        },
        "ru": {
            "q": "Может ли мастер во Флориде заменить дверной замок или поставить умный замок?",
            "a": "Да, Double Duty Crew делает это в округах Miami-Dade, Broward и Palm Beach. Меняем ваш замок на такой же, купленный вами, за $[R2], а ваш умный замок на батарейках ставим в существующие отверстия от засова, без сверления, за $[R2S]. Перекодировкой личинок мы не занимаемся никогда; для этого и для вскрытия двери звоните слесарю.",
            "steps": ["Назовите город и пришлите фото торца двери и замка с обеих сторон.",
                      "Новый замок или умный замок покупаете вы; проверьте, что он подходит под существующие отверстия и толщину двери.",
                      "Снимаем старый замок и ставим новый в те же отверстия, не сверля и не подрезая дверь.",
                      "В умный замок вставляем батарейки, проверяем, что засов ходит свободно, а подключение к приложению делаете вы.",
                      "Минимальный выезд $[MIN], поэтому один замок без других работ стоит $[MIN]; оплата после работы."],
            "note": "Никакой перекодировки и никаких новых отверстий. Здание может требовать ключ или код, а дверь в общий коридор может быть противопожарной, и к замку на ней свои требования; уточните в ассоциации до покупки.",
        },
        "uk": {
            "q": "Чи може майстер у Флориді замінити дверний замок або поставити розумний замок?",
            "a": "Так, Double Duty Crew робить це в округах Miami-Dade, Broward і Palm Beach. Міняємо ваш замок на такий самий, куплений вами, за $[R2], а ваш розумний замок на батарейках ставимо в наявні отвори від засува, без свердління, за $[R2S]. Перекодуванням личинок ми не займаємося ніколи; для цього і для відчинення дверей телефонуйте слюсарю.",
            "steps": ["Назвіть місто й надішліть фото торця дверей і замка з обох боків.",
                      "Новий замок чи розумний замок купуєте ви; перевірте, що він пасує до наявних отворів і товщини дверей.",
                      "Знімаємо старий замок і ставимо новий у ті самі отвори, не свердлячи й не підрізаючи двері.",
                      "У розумний замок вставляємо батарейки, перевіряємо, що засув ходить вільно, а під'єднання до застосунку робите ви.",
                      "Мінімальний виїзд $[MIN], тож один замок без інших робіт коштує $[MIN]; оплата після роботи."],
            "note": "Жодного перекодування і жодних нових отворів. Будівля може вимагати ключ або код, а двері до спільного коридору можуть бути протипожежними, і до замка на них свої вимоги; уточніть в асоціації до купівлі.",
        },
        "es": {
            "q": "¿Un handyman puede cambiar una cerradura o instalar una cerradura inteligente en Florida?",
            "a": "Sí, Double Duty Crew lo hace en los condados de Miami-Dade, Broward y Palm Beach. Cambiamos su cerradura por una igual que usted compra por $[R2], e instalamos su cerradura inteligente de baterías en los agujeros del cerrojo existente, sin taladrar, por $[R2S]. Nunca cambiamos combinaciones de cilindros; para eso o para abrir una puerta trabada, llame a un cerrajero.",
            "steps": ["Díganos la ciudad y envíe una foto del canto de la puerta y de la cerradura por ambos lados.",
                      "Usted compra la cerradura nueva o la inteligente; verifique que sirva para los agujeros existentes y el grosor de la puerta.",
                      "Quitamos la cerradura vieja y colocamos la nueva en los mismos agujeros, sin taladrar ni cortar la puerta.",
                      "En la cerradura inteligente ponemos las baterías y verificamos que el cerrojo corra libre; usted la vincula con la app de su teléfono.",
                      "La visita mínima es $[MIN], así que una sola cerradura sin otros trabajos se cobra $[MIN]; paga después del trabajo."],
            "note": "No cambiamos combinaciones ni hacemos agujeros nuevos. El edificio puede exigir una llave o el código, y una puerta que da al pasillo común puede ser cortafuego, con sus propias reglas para la cerradura; consulte con la asociación antes de comprar.",
        },
    },
    # 4. Floating shelves on concrete (W6)
    {
        "slug": "floating-shelves-concrete-wall-cost",
        "updated": "2026-12-29",
        "services": ["tv-mounting"],
        "en": {
            "title": "Floating shelf installation on concrete: cost",
            "desc": "Up to 2 floating shelves: $[W6], each extra one $[W6x]. Concrete costs no more, tile is priced by photo. The visit minimum is $[MIN].",
            "q": "How much does it cost to install floating shelves on a concrete wall?",
            "a": "Double Duty Crew installs up to 2 floating shelves for $[W6] and each extra shelf for $[W6x], and a concrete or block wall does not change the price. We drill with a hammer drill and set concrete anchors, but how much a shelf can hold depends on its own bracket and the maker's weight rating, not only on the wall. Drywall on metal studs adds $[METALSHELF] per shelf set, and tile is priced by photo.",
            "steps": ["Send the shelf brand and model, its length, and a photo of the wall where it goes.",
                      "We check the wall type: concrete and block take concrete anchors; metal studs and tile change the hardware.",
                      "We mark a level line, drill, and fix the hidden bracket so the shelf sits flat and does not tip forward.",
                      "We tell you the load the hardware is rated for. Check the shelf maker's own limit too: weight at the front edge pulls much harder on the wall than weight close to it.",
                      "You pay after the job, and wall mounting has a 12-month guarantee."],
            "note": "We do not cut into walls for hidden wiring or lights under shelves; that is work for a licensed electrician.",
        },
        "ru": {
            "title": "Парящие полки на бетонную стену: цена монтажа",
            "desc": "До двух парящих полок: $[W6], каждая следующая $[W6x]. За бетон не доплачиваете, плитку считаем по фото. Минимум выезда $[MIN].",
            "q": "Сколько стоит повесить парящие полки на бетонную стену?",
            "a": "Double Duty Crew вешает до 2 парящих полок за $[W6], каждую следующую за $[W6x], и бетонная или блочная стена цену не меняет. Сверлим перфоратором и ставим анкеры по бетону, но сколько выдержит полка, зависит от её крепления и нагрузки, указанной производителем, а не только от стены. Гипсокартон на металлическом профиле +$[METALSHELF] за комплект полок, плитка — по фото.",
            "steps": ["Пришлите бренд и модель полки, её длину и фото стены, где она будет.",
                      "Определяем тип стены: для бетона и блока берём анкеры по бетону, а для гипсокартона на металлических стойках и для плитки нужен другой крепёж.",
                      "Размечаем по уровню, сверлим и ставим скрытый кронштейн, чтобы полка стояла ровно и не наклонялась вперёд.",
                      "Говорим, на какую нагрузку рассчитан крепёж. Проверьте и предел от производителя полки: вещь у переднего края нагружает крепление намного сильнее, чем такая же вещь у стены.",
                      "Оплата после работы, гарантия на настенный монтаж 12 месяцев."],
            "note": "Стены под скрытую проводку или подсветку полок мы не штробим; это работа лицензированного электрика.",
        },
        "uk": {
            "title": "Плаваючі полиці на бетонну стіну: ціна монтажу",
            "desc": "До двох плаваючих полиць: $[W6], кожна наступна $[W6x]. За бетон не доплачуєте, плитку рахуємо за фото. Мінімум виїзду $[MIN].",
            "q": "Скільки коштує повісити плаваючі полиці на бетонну стіну?",
            "a": "Double Duty Crew вішає до 2 плаваючих полиць за $[W6], кожну наступну за $[W6x], і бетонна чи блочна стіна ціну не змінює. Свердлимо перфоратором і ставимо анкери по бетону, але скільки витримає полиця, залежить від її кріплення та навантаження, вказаного виробником, а не лише від стіни. Гіпсокартон на металевому профілі +$[METALSHELF] за комплект полиць, плитка — за фото.",
            "steps": ["Надішліть бренд і модель полиці, її довжину та фото стіни, де вона буде.",
                      "Визначаємо тип стіни: у бетон і блок ідуть анкери по бетону, на металевому профілі та плитці кріплення інше.",
                      "Розмічаємо за рівнем, свердлимо і ставимо прихований кронштейн, щоб полиця була рівною і не хилилася вперед.",
                      "Кажемо, на яке навантаження розраховане кріплення. Перевірте й межу від виробника полиці: вага біля переднього краю тягне стіну значно сильніше, ніж вага біля самої стіни.",
                      "Оплата після роботи, на монтаж на стіну гарантія 12 місяців."],
            "note": "Стіни під приховану проводку чи підсвітку полиць ми не штробимо; це робота ліцензованого електрика.",
        },
        "es": {
            "title": "Instalar repisas flotantes en concreto: precio",
            "desc": "Hasta 2 repisas flotantes: $[W6], cada una adicional $[W6x]. El concreto no suma; el azulejo se cotiza por foto. La visita mínima es de $[MIN].",
            "q": "¿Cuánto cuesta instalar repisas flotantes en una pared de concreto?",
            "a": "Double Duty Crew instala hasta 2 repisas flotantes por $[W6] y cada repisa adicional por $[W6x], y una pared de concreto o bloque no cambia el precio. Taladramos con rotomartillo y ponemos anclajes para concreto, pero el peso que aguanta una repisa depende de su propio soporte y de la capacidad que indica el fabricante, no solo de la pared. El drywall sobre perfiles metálicos suma $[METALSHELF] por juego de repisas, y una pared con azulejos se cotiza por foto.",
            "steps": ["Envíe la marca y el modelo de la repisa, su largo y una foto de la pared donde va.",
                      "Revisamos el tipo de pared: concreto y bloque llevan anclajes para concreto; los perfiles metálicos y la cerámica cambian los herrajes.",
                      "Marcamos una línea a nivel, taladramos y fijamos el soporte oculto para que la repisa quede nivelada y no se incline hacia adelante.",
                      "Le decimos cuánto peso soporta el herraje según su fabricante. Revise también el límite del fabricante de la repisa: el peso en el borde delantero tira de la pared mucho más que el peso cerca de ella.",
                      "Paga después del trabajo, y el montaje en pared tiene 12 meses de garantía."],
            "note": "No abrimos paredes para cables ocultos ni luces bajo las repisas; eso es trabajo para un electricista con licencia.",
        },
    },
    # 5. Closet systems (W9, A4)
    {
        "slug": "closet-system-installation-elfa-boaxel",
        "updated": "2026-12-29",
        "services": ["closets", "furniture-assembly"],
        "en": {
            "title": "Elfa, ClosetMaid and IKEA BOAXEL installation",
            "desc": "We install the closet system you bought, Elfa, ClosetMaid or IKEA BOAXEL: from $[W9], priced by photo. IKEA PAX: from $[A4] per section.",
            "q": "Do you install closet systems like Elfa, ClosetMaid or Boaxel?",
            "a": "Yes: Double Duty Crew installs wall-hung closet systems and shelving such as Elfa, ClosetMaid and IKEA Boaxel, priced by photo from $[W9]. If you would rather have a freestanding wardrobe, an IKEA PAX or similar large wardrobe starts at $[A4] per section. The firm price depends on the closet width, the number of rails and shelves, and the wall type.",
            "steps": ["Send the design or parts list from the store, the closet measurements, and a photo of the empty closet walls.",
                      "We check the wall: concrete, block, drywall on wood studs or on metal studs each take different anchors.",
                      "We hang the top track level, then the standards, shelves, baskets and rods to your plan.",
                      "Before we leave, we check that everything sits firmly. How much it holds is set by the maker for each part: IKEA gives 71 lb for a metal BOAXEL shelf 31½ by 15¾ inches and 55 lb for a clothes rail 31½ inches wide.",
                      "You pay after the job; the firm price is agreed from the photo before we come."],
            "note": "We install systems you have bought; we do not design or build custom carpentry closets.",
        },
        "ru": {
            "title": "Монтаж гардеробных Elfa, ClosetMaid и BOAXEL",
            "desc": "Поставим купленную вами систему Elfa, ClosetMaid или IKEA BOAXEL: от $[W9], цена по фото. IKEA PAX: от $[A4] за секцию.",
            "q": "Вы устанавливаете гардеробные системы вроде Elfa, ClosetMaid или Boaxel?",
            "a": "Да: Double Duty Crew устанавливает навесные гардеробные системы и стеллажи вроде Elfa, ClosetMaid и IKEA Boaxel, цена по фото, от $[W9]. Если вам удобнее отдельно стоящий шкаф, IKEA PAX или похожий большой шкаф стоит от $[A4] за секцию. Точная цена зависит от ширины гардеробной, количества штанг и полок и типа стены.",
            "steps": ["Пришлите проект или список деталей из магазина, размеры гардеробной и фото пустых стен.",
                      "Проверяем стену: бетон, блок, гипсокартон на деревянном или металлическом каркасе — у каждой свои анкеры.",
                      "Вешаем верхнюю рейку по уровню, затем стойки, полки, корзины и штанги по вашему плану.",
                      "Перед уходом проверяем, что всё сидит крепко. Сколько выдержит каждая деталь, указывает производитель: у IKEA это 71 фунт (32 кг) для металлической полки BOAXEL 31½ на 15¾ дюйма и 55 фунтов (25 кг) для штанги шириной 31½ дюйма.",
                      "Оплата после работы; точную цену согласуем по фото до приезда."],
            "note": "Ставим купленные вами системы; гардеробные на заказ мы не проектируем и не делаем столярку.",
        },
        "uk": {
            "title": "Монтаж гардеробних Elfa, ClosetMaid та BOAXEL",
            "desc": "Поставимо куплену вами систему Elfa, ClosetMaid чи IKEA BOAXEL: від $[W9], ціна за фото. IKEA PAX: від $[A4] за секцію.",
            "q": "Ви встановлюєте гардеробні системи на кшталт Elfa, ClosetMaid чи Boaxel?",
            "a": "Так: Double Duty Crew встановлює навісні гардеробні системи та стелажі на кшталт Elfa, ClosetMaid та IKEA Boaxel, ціна за фото, від $[W9]. Якщо вам зручніша окрема шафа, IKEA PAX або схожа велика шафа коштує від $[A4] за секцію. Точна ціна залежить від ширини гардеробної, кількості штанг і полиць та типу стіни.",
            "steps": ["Надішліть проєкт або список деталей із магазину, розміри гардеробної та фото порожніх стін.",
                      "Перевіряємо стіну: бетон, блок, гіпсокартон на дерев'яному чи металевому каркасі — у кожної свої анкери.",
                      "Вішаємо верхню рейку за рівнем, потім стійки, полиці, кошики та штанги за вашим планом.",
                      "Перед від'їздом перевіряємо, що все сидить міцно. Скільки витримає кожна деталь, вказує виробник: в IKEA це 71 фунт (32 кг) для металевої полиці BOAXEL 31½ на 15¾ дюйма і 55 фунтів (25 кг) для штанги завширшки 31½ дюйма.",
                      "Оплата після роботи; точну ціну погоджуємо за фото до приїзду."],
            "note": "Ставимо куплені вами системи; гардеробні на замовлення ми не проєктуємо і столярку не робимо.",
        },
        "es": {
            "title": "Instalación de clósets Elfa, ClosetMaid y BOAXEL",
            "desc": "Instalamos el sistema de clóset que usted compró, Elfa, ClosetMaid o IKEA BOAXEL: desde $[W9], según foto. IKEA PAX: desde $[A4] por sección.",
            "q": "¿Instalan sistemas de clóset como Elfa, ClosetMaid o Boaxel?",
            "a": "Sí: Double Duty Crew instala sistemas de clóset y repisas colgados en la pared como Elfa, ClosetMaid e IKEA Boaxel, cotizados por foto desde $[W9]. Si prefiere un ropero independiente, un IKEA PAX o un ropero grande similar cuesta desde $[A4] por sección. El precio final depende del ancho del clóset, la cantidad de barras y repisas y el tipo de pared.",
            "steps": ["Envíe el diseño o la lista de piezas de la tienda, las medidas del clóset y una foto de las paredes vacías.",
                      "Revisamos la pared: concreto, bloque, drywall sobre madera o sobre perfiles metálicos llevan anclajes distintos.",
                      "Colgamos el riel superior a nivel y luego los soportes, repisas, canastas y barras según su plan.",
                      "Antes de irnos revisamos que todo quede firme. Cuánto aguanta lo fija el fabricante para cada pieza: IKEA indica 71 lb (32 kg) para una repisa metálica BOAXEL de 31½ por 15¾ pulgadas y 55 lb (25 kg) para una barra de 31½ pulgadas.",
                      "Paga después del trabajo; el precio final se acuerda por foto antes de la visita."],
            "note": "Instalamos sistemas que usted compró; no diseñamos ni fabricamos clósets de carpintería a medida.",
        },
    },
    # 6. Grill, patio umbrella, outdoor set (A9, A7)
    {
        "slug": "grill-patio-furniture-assembly-cost",
        "updated": "2026-12-29",
        "services": ["furniture-assembly"],
        "en": {
            "q": "How much does it cost to assemble a grill, a patio umbrella or an outdoor furniture set?",
            "a": "Double Duty Crew assembles a grill or a patio umbrella for $[A9] to $[A9max], depending on the model, and an outdoor set of a table and 4 chairs from $[A7]. We do not build gazebos or pergolas. Connecting a grill to a gas line is not our work; a natural-gas hookup is for a licensed gas pro.",
            "steps": ["Send the brand and model and a photo of the box label, so we can name the firm price.",
                      "We assemble furniture and umbrellas on the balcony, patio or terrace, and a grill where it is allowed to stand. The packaging stays out of the way.",
                      "For an umbrella we set it in your base and check it opens, tilts and locks.",
                      "You pay after the job, and assembly has a 90-day guarantee."],
            "note": "No gazebos, no gas lines. In a condo or apartment building, Florida's fire code does not let you use or keep a gas or charcoal grill on a balcony, under an overhang or within 10 feet of the building. A listed electric tabletop grill with up to 200 square inches of cooking surface is allowed. Single-family homes and duplexes are outside this rule. Your building can be stricter, so ask before you buy.",
        },
        "ru": {
            "q": "Сколько стоит собрать гриль, уличный зонт или комплект садовой мебели?",
            "a": "Double Duty Crew собирает гриль или уличный зонт за $[A9]–[[A9max]] в зависимости от модели, а уличный комплект из стола и 4 стульев — от $[A7]. Беседки и перголы мы не собираем. Подключение гриля к природному газу — не наша работа: его делает лицензированный газовщик.",
            "steps": ["Пришлите бренд и модель и фото этикетки на коробке, чтобы назвать точную цену.",
                      "Мебель и зонт собираем на балконе, патио или террасе, а гриль там, где ему можно стоять. Упаковку убираем из-под ног.",
                      "Зонт ставим в вашу подставку и проверяем, что он открывается, наклоняется и фиксируется.",
                      "Оплата после работы, на сборку гарантия 90 дней."],
            "note": "Никаких беседок и газовых линий. В кондо и многоквартирных домах пожарный кодекс Флориды не разрешает пользоваться газовым или угольным грилем и хранить его на балконе, под навесом и ближе 10 футов (3 м) от здания. Сертифицированный настольный электрогриль с поверхностью до 200 кв. дюймов (около 1300 см²) можно. На частные дома и дуплексы это правило не распространяется. Правила вашего дома могут быть строже, поэтому спросите до покупки.",
        },
        "uk": {
            "q": "Скільки коштує зібрати гриль, вуличну парасолю або комплект садових меблів?",
            "a": "Double Duty Crew збирає гриль або вуличну парасолю за $[A9]–[[A9max]] залежно від моделі, а вуличний комплект зі столу та 4 стільців — від $[A7]. Альтанки та перголи ми не збираємо. Під'єднання гриля до природного газу — не наша робота: його робить ліцензований газовик.",
            "steps": ["Надішліть бренд і модель та фото етикетки на коробці, щоб назвати точну ціну.",
                      "Меблі та парасолю збираємо на балконі, патіо чи терасі, а гриль там, де йому можна стояти. Пакування прибираємо з-під ніг.",
                      "Парасолю ставимо у вашу підставку й перевіряємо, що вона відкривається, нахиляється та фіксується.",
                      "Оплата після роботи, на збирання гарантія 90 днів."],
            "note": "Жодних альтанок і газових ліній. У кондо та багатоквартирних будинках пожежний кодекс Флориди не дозволяє користуватися газовим чи вугільним грилем і зберігати його на балконі, під навісом і ближче ніж 10 футів (3 м) від будівлі. Сертифікований настільний електрогриль із поверхнею до 200 кв. дюймів (близько 1300 см²) можна. На приватні будинки й дуплекси це правило не поширюється. Правила вашого будинку можуть бути суворішими, тому запитайте до купівлі.",
        },
        "es": {
            "q": "¿Cuánto cuesta armar una parrilla, una sombrilla de patio o un juego de muebles de exterior?",
            "a": "Double Duty Crew arma una parrilla o una sombrilla de patio por $[A9] a $[A9max], según el modelo, y un juego de exterior de mesa y 4 sillas desde $[A7]. No armamos gazebos ni pérgolas. Conectar una parrilla a una línea de gas no es nuestro trabajo; eso le corresponde a un técnico de gas con licencia.",
            "steps": ["Envíe la marca y el modelo y una foto de la etiqueta de la caja para darle el precio final.",
                      "Armamos los muebles y la sombrilla en el balcón, el patio o la terraza, y la parrilla donde esté permitido tenerla. Apartamos el empaque para que no estorbe.",
                      "La sombrilla la colocamos en su base y verificamos que abra, se incline y quede trabada.",
                      "Paga después del trabajo, y el armado tiene 90 días de garantía."],
            "note": "Sin gazebos ni líneas de gas. En condominios y edificios de apartamentos, el código de incendios de Florida no permite usar ni guardar una parrilla de gas o carbón en el balcón, bajo un techo saliente ni a menos de 10 pies (3 m) del edificio. Sí se permite una parrilla eléctrica de mesa certificada con hasta 200 pulgadas cuadradas (unos 1300 cm²) de superficie. Las casas unifamiliares y los dúplex quedan fuera de esta regla. Su edificio puede ser más estricto: pregunte antes de comprar.",
        },
    },
    # 7. Fitness equipment (A10)
    {
        "slug": "treadmill-fitness-equipment-assembly-cost",
        "updated": "2026-12-22",
        "services": ["furniture-assembly", "heavy-lifting"],
        "en": {
            "q": "How much does it cost to assemble a treadmill, an exercise bike or a home gym rack?",
            "a": "Double Duty Crew assembles fitness equipment such as a treadmill, an exercise bike or a squat rack for $[A10] to $[A10max], depending on the model. Treadmill and rack boxes are heavy, so two of us do the job, which is safer for you, for us and for the floors. We plug the machine into an existing outlet; any new outlet or hardwired circuit is for a licensed electrician.",
            "steps": ["Send the brand and model and a photo of the box labels; the price depends on the number of boxes and parts.",
                      "Pick the spot first: near an outlet, with clearance behind a treadmill as the manual says, and a mat under it.",
                      "Two of us unpack and lift the heavy frame and deck in the room where the machine will stand.",
                      "We assemble, level the feet, tighten every bolt, and run the machine at low speed to check it.",
                      "You pay after the job, and assembly has a 90-day guarantee."],
            "note": "No electrical work. In a condo, check the building's rules on heavy equipment and freight elevator booking for delivery day.",
        },
        "ru": {
            "q": "Сколько стоит собрать беговую дорожку, велотренажёр или силовую раму?",
            "a": "Double Duty Crew собирает тренажёры — беговую дорожку, велотренажёр или силовую раму — за $[A10]–[[A10max]] в зависимости от модели. Коробки с дорожкой и рамой тяжёлые, поэтому работаем вдвоём: так безопаснее для вас, для нас и для пола. Тренажёр включаем в существующую розетку; новая розетка или отдельная линия — это для лицензированного электрика.",
            "steps": ["Пришлите бренд и модель и фото этикеток на коробках; цена зависит от количества коробок и деталей.",
                      "Сначала выберите место: рядом с розеткой, с зазором за дорожкой по инструкции и ковриком под ней.",
                      "Вдвоём распаковываем и поднимаем тяжёлую раму и полотно прямо в комнате, где будет стоять тренажёр.",
                      "Собираем, выставляем ножки по уровню, протягиваем все болты и запускаем на малой скорости для проверки.",
                      "Оплата после работы, на сборку гарантия 90 дней."],
            "note": "Электромонтаж не делаем. В кондо заранее проверьте правила здания о тяжёлом оборудовании и бронь грузового лифта на день доставки.",
        },
        "uk": {
            "q": "Скільки коштує зібрати бігову доріжку, велотренажер або силову раму?",
            "a": "Double Duty Crew збирає тренажери — бігову доріжку, велотренажер чи силову раму — за $[A10]–[[A10max]] залежно від моделі. Коробки з доріжкою та рамою важкі, тому працюємо удвох: так безпечніше для вас, для нас і для підлоги. Тренажер вмикаємо в наявну розетку; нова розетка чи окрема лінія — це для ліцензованого електрика.",
            "steps": ["Надішліть бренд і модель та фото етикеток на коробках; ціна залежить від кількості коробок і деталей.",
                      "Спершу оберіть місце: біля розетки, із зазором за доріжкою за інструкцією та килимком під нею.",
                      "Удвох розпаковуємо й піднімаємо важку раму та полотно просто в кімнаті, де стоятиме тренажер.",
                      "Збираємо, виставляємо ніжки за рівнем, протягуємо всі болти й запускаємо на малій швидкості для перевірки.",
                      "Оплата після роботи, на збирання гарантія 90 днів."],
            "note": "Електромонтаж не робимо. У кондо заздалегідь перевірте правила будівлі щодо важкого обладнання та бронювання вантажного ліфта на день доставки.",
        },
        "es": {
            "q": "¿Cuánto cuesta armar una caminadora, una bicicleta estática o un rack de gimnasio en casa?",
            "a": "Double Duty Crew arma equipos de ejercicio como una caminadora, una bicicleta estática o un rack de sentadillas por $[A10] a $[A10max], según el modelo. Las cajas de caminadoras y racks son pesadas, así que trabajamos dos personas, lo que es más seguro para usted, para nosotros y para el piso. Conectamos la máquina a un tomacorriente existente; un tomacorriente nuevo o un circuito dedicado le corresponde a un electricista con licencia.",
            "steps": ["Envíe la marca y el modelo y una foto de las etiquetas de las cajas; el precio depende de la cantidad de cajas y piezas.",
                      "Elija primero el lugar: cerca de un tomacorriente, con el espacio libre detrás de la caminadora que pide el manual y un tapete debajo.",
                      "Entre dos desempacamos y levantamos el marco y la banda pesados en el mismo cuarto donde va a quedar la máquina.",
                      "Armamos, nivelamos las patas, apretamos todos los tornillos y la probamos a baja velocidad.",
                      "Paga después del trabajo, y el armado tiene 90 días de garantía."],
            "note": "No hacemos trabajos eléctricos. En un condominio, revise las reglas del edificio sobre equipos pesados y la reserva del elevador de carga para el día de la entrega.",
        },
    },
    # 8. Storm panels (H2)
    {
        "slug": "storm-panels-hurricane-shutters-put-up",
        "updated": "2026-12-29",
        "sources": [("National Weather Service", "https://www.weather.gov/safety/hurricane-ww"), ("National Weather Service, preparedness guide", "https://www.weather.gov/media/mob/pdf/GulfCoastHurricanePrep.pdf"), ("Florida Statutes 718.113", "https://www.flsenate.gov/Laws/Statutes/2026/718.113")],
        "services": ["home-setup"],
        "en": {
            "q": "Can you put up my hurricane storm panels before a storm?",
            "a": "Yes, if they are your own panels and the tracks are already on the building: Double Duty Crew puts up or takes down storm panels on existing tracks, priced by photo from $[H2]. We do not install new tracks or shutters, and we do no roof or window work. Demand jumps when a storm is forecast, so book early in hurricane season rather than when the cone is on the news. The National Hurricane Center issues a hurricane watch 48 hours before it expects tropical-storm-force winds and a warning 36 hours before. By the warning, all preparations should be complete. If officials order you to evacuate, leave at once.",
            "steps": ["Send photos of the panels, how they are stored and labeled, and the windows and doors with their tracks.",
                      "We agree the price and a date; one booking can cover putting them up and taking them down after the storm.",
                      "We carry the panels from storage and set each one in its labeled spot on the existing tracks with your fasteners. One entrance must stay easy to use, the National Weather Service says, so choose it before we start.",
                      "After the storm we take them down, stack them back in storage and send you photos.",
                      "Work above 8 ft on a ladder adds $[LADDER] per visit; you pay after the job."],
            "note": "Your panels and existing tracks only. In a condo, the association's rules decide who installs shutters and when; check with the building first. Florida law makes every residential condo board adopt hurricane protection specifications for its buildings, so ask the office for a copy.",
        },
        "ru": {
            "q": "Можете поставить мои штормовые панели перед ураганом?",
            "a": "Да, если панели ваши и направляющие уже есть на здании: Double Duty Crew ставит или снимает штормовые панели на существующих направляющих, цена по фото, от $[H2]. Новые направляющие и ставни мы не устанавливаем, работ по крыше и окнам не делаем. Когда объявляют шторм, спрос резко растёт, поэтому бронируйте в начале сезона ураганов, а не когда конус прогноза уже в новостях. Национальный центр ураганов объявляет наблюдение (hurricane watch) за 48 часов до ожидаемого штормового ветра, а предупреждение (hurricane warning) за 36 часов. К предупреждению вся подготовка должна быть закончена. Если власти приказали эвакуироваться, уезжайте сразу.",
            "steps": ["Пришлите фото панелей, где и как они хранятся и подписаны, и окон и дверей с направляющими.",
                      "Согласуем цену и дату; одним заказом можно оформить и установку, и снятие после шторма.",
                      "Приносим панели со склада и ставим каждую на её подписанное место на существующих направляющих вашим крепежом. Один вход должен оставаться легко доступным, так советует Национальная метеослужба, поэтому выберите его до начала работы.",
                      "После шторма снимаем, складываем обратно на хранение и присылаем фото.",
                      "Работа на стремянке выше 8 футов (около 2,4 м) +$[LADDER] за выезд; оплата после работы."],
            "note": "Только ваши панели и существующие направляющие. В кондо кто и когда ставит ставни, решают правила ассоциации; сначала уточните у управляющего. Закон Флориды обязывает правление каждого жилого кондо принять требования к защите от ураганов для своих зданий, поэтому попросите копию в офисе.",
        },
        "uk": {
            "q": "Можете поставити мої штормові панелі перед ураганом?",
            "a": "Так, якщо панелі ваші й напрямні вже є на будівлі: Double Duty Crew ставить або знімає штормові панелі на наявних напрямних, ціна за фото, від $[H2]. Нові напрямні та віконниці ми не встановлюємо, робіт із дахом і вікнами не робимо. Коли оголошують шторм, попит різко зростає, тож бронюйте на початку сезону ураганів, а не коли конус прогнозу вже в новинах. Національний центр ураганів оголошує спостереження (hurricane watch) за 48 годин до очікуваного штормового вітру, а попередження (hurricane warning) за 36 годин. До попередження вся підготовка має бути завершена. Якщо влада наказала евакуюватися, їдьте одразу.",
            "steps": ["Надішліть фото панелей, де й як вони зберігаються та підписані, а також вікон і дверей із напрямними.",
                      "Погоджуємо ціну й дату; одне бронювання може включати встановлення та зняття після шторму.",
                      "Приносимо панелі зі сховища й ставимо кожну на її підписане місце на наявних напрямних вашим кріпленням. Один вхід має лишатися легкодоступним, так радить Національна метеослужба, тож оберіть його до початку роботи.",
                      "Після шторму знімаємо, складаємо назад на зберігання й надсилаємо фото.",
                      "Робота на драбині вище 8 футів (близько 2,4 м) +$[LADDER] за виїзд; оплата після роботи."],
            "note": "Лише ваші панелі та наявні напрямні. У кондо хто й коли ставить віконниці, вирішують правила асоціації; спершу уточніть в управителя. Закон Флориди зобовʼязує правління кожного житлового кондо ухвалити вимоги до захисту від ураганів для своїх будівель, тож попросіть копію в офісі.",
        },
        "es": {
            "q": "¿Pueden poner mis paneles contra huracanes antes de una tormenta?",
            "a": "Sí, si son sus propios paneles y los rieles ya están en el edificio: Double Duty Crew pone o quita paneles contra tormentas en rieles existentes, cotizado por foto desde $[H2]. No instalamos rieles ni contraventanas nuevas, y no hacemos trabajos de techo ni de ventanas. Cuando anuncian una tormenta la demanda se dispara, así que reserve temprano en la temporada de huracanes y no cuando el cono ya está en las noticias. El Centro Nacional de Huracanes emite una vigilancia de huracán 48 horas antes de los vientos de tormenta tropical que espera, y un aviso 36 horas antes. Con el aviso, todos los preparativos ya deben estar terminados. Si las autoridades ordenan evacuar, salga de inmediato.",
            "steps": ["Envíe fotos de los paneles, de dónde y cómo están guardados y marcados, y de las ventanas y puertas con sus rieles.",
                      "Acordamos el precio y la fecha; una sola reserva puede incluir ponerlos y quitarlos después de la tormenta.",
                      "Llevamos los paneles desde donde están guardados y colocamos cada uno en su lugar marcado en los rieles existentes, con las fijaciones que usted tiene. Una entrada debe quedar fácil de usar, según el Servicio Meteorológico Nacional; elíjala antes de que empecemos.",
                      "Después de la tormenta los quitamos, los guardamos de nuevo y le enviamos fotos.",
                      "El trabajo en escalera a más de 8 pies suma $[LADDER] por visita; paga después del trabajo."],
            "note": "Solo sus paneles y rieles existentes. En un condominio, las reglas de la asociación deciden quién pone las contraventanas y cuándo; consulte primero con la administración del edificio. La ley de Florida obliga a la junta de cada condominio residencial a adoptar especificaciones de protección contra huracanes para sus edificios, así que pida una copia en la oficina.",
        },
    },
    # 9. Bathroom accessories (W8, R1)
    {
        "slug": "bathroom-accessories-towel-bar-install",
        "updated": "2026-12-29",
        "sources": [("Taymor", "https://www.taymor.com/hubfs/Website%20Resources/Installation%20Templates/Bath%20Hardware%20Placement%20Guide%20EN%20FR.pdf"), ("Moen", "https://solutions.moen.com/Article_Library/What_Height_Should_My_Shower_Rod_Be_Installed"), ("Kohler", "https://resources.kohler.com/webassets/kpna/catalog/pdf/en/K-24755_spec_US-CA_Kohler_en.pdf"), ("U.S. Access Board, ADA 609.8", "https://www.access-board.gov/ada/chapter/ch06/")],
        "services": ["small-repairs"],
        "en": {
            "q": "How much does it cost to install towel bars, hooks and a shower rod?",
            "a": "Double Duty Crew installs a bathroom set of 2 to 4 pieces, such as towel bars, hooks and a shower rod, for $[W8], and drilling into tile adds $[W8tile] for the whole set, a fixed price with no photo needed. A single piece is $[R1]. The visit minimum is $[MIN], so the set without tile, or a single piece, comes to $[MIN] if it is the only job of the visit.",
            "steps": ["Buy the accessories and tell us where each piece should go. A photo of the wall helps us bring the right anchors; the price stays the same without it.",
                      "Taymor, a maker of bath hardware, suggests a towel bar 36 to 48 inches from the floor, a paper holder 26 inches from the floor and 8 inches in front of the toilet, and a towel ring 14 to 18 inches above the counter. Moen gives an example for the shower: with a 72-inch curtain, a rod at 78 inches leaves the curtain about 6 inches above the floor. Check the sheet of your own piece, then mark the wall with tape and we drill there.",
                      "We find what is behind the surface: tile, drywall, concrete or a stud, and pick the anchors for it.",
                      "On tile we drill with a tile bit at low speed, in grout lines where the layout allows, to avoid cracks.",
                      "We level and fix each piece and seal around the screws on tile near the shower. A towel bar is not a grab bar. Kohler says so in its own spec sheet, so please do not lean on it. A safety grab bar is a separate product: under the ADA standard it has to hold 250 pounds.",
                      "You pay after the job."],
            "note": "We do not touch faucets, shower valves or pipes; that is for a licensed plumber.",
        },
        "ru": {
            "q": "Сколько стоит повесить полотенцедержатели, крючки и штангу для шторки?",
            "a": "Double Duty Crew вешает набор для ванной из 2–4 предметов — полотенцедержатели, крючки, штангу для шторки — за $[W8], а сверление плитки добавляет $[W8tile] за весь набор, фиксированно и без фото. Один предмет стоит $[R1]. Минимальный выезд $[MIN], поэтому набор без плитки или один предмет без других работ обойдётся в $[MIN].",
            "steps": ["Купите аксессуары и скажите, где должен висеть каждый предмет. Фото стены поможет взять подходящие анкеры; цена без него та же.",
                      "Taymor, производитель аксессуаров для ванной, советует полотенцедержатель на 36–48 дюймах (91–122 см) от пола, держатель бумаги на 26 дюймах (66 см) от пола и на 8 дюймов (20 см) впереди унитаза, кольцо для полотенца на 14–18 дюймов (36–46 см) выше столешницы. Moen приводит пример для душа: со шторкой 72 дюйма (183 см) штанга на 78 дюймах (198 см) оставит около 6 дюймов (15 см) до пола. Проверьте лист своего изделия, отметьте место скотчем, и мы просверлим там.",
                      "Определяем, что под поверхностью: плитка, гипсокартон, бетон или стойка каркаса, и подбираем анкеры.",
                      "Плитку сверлим сверлом по плитке на малых оборотах, по швам, где позволяет раскладка, чтобы не было трещин.",
                      "Выставляем по уровню, крепим каждый предмет и герметизируем шурупы в плитке возле душа. Полотенцедержатель не заменяет поручень. Kohler прямо пишет об этом в своей спецификации, поэтому не опирайтесь на него. Поручень безопасности ставят отдельно: по стандарту ADA он должен держать 250 фунтов (113 кг).",
                      "Оплата после работы."],
            "note": "Смесители, краны и трубы не трогаем; это для лицензированного сантехника.",
        },
        "uk": {
            "q": "Скільки коштує повісити тримачі для рушників, гачки та штангу для шторки?",
            "a": "Double Duty Crew вішає набір для ванної з 2–4 предметів — тримачі для рушників, гачки, штангу для шторки — за $[W8], а свердління плитки додає $[W8tile] за весь набір, фіксовано й без фото. Один предмет коштує $[R1]. Мінімальний виїзд $[MIN], тож набір без плитки або один предмет без інших робіт обійдеться в $[MIN].",
            "steps": ["Купіть аксесуари та скажіть, де має висіти кожен предмет. Фото стіни допоможе взяти потрібні анкери; ціна без нього та сама.",
                      "Taymor, виробник аксесуарів для ванної, радить тримач для рушника на 36–48 дюймах (91–122 см) від підлоги, тримач паперу на 26 дюймах (66 см) від підлоги й на 8 дюймів (20 см) попереду унітаза, кільце для рушника на 14–18 дюймів (36–46 см) вище стільниці. Moen наводить приклад для душу: зі шторкою 72 дюйми (183 см) штанга на 78 дюймах (198 см) залишить близько 6 дюймів (15 см) до підлоги. Перевірте аркуш свого виробу, позначте місце скотчем, і ми просвердлимо там.",
                      "Визначаємо, що під поверхнею: плитка, гіпсокартон, бетон чи стійка каркаса, і добираємо анкери.",
                      "Плитку свердлимо свердлом по плитці на малих обертах, по швах, де дозволяє розкладка, щоб не було тріщин.",
                      "Виставляємо за рівнем, кріпимо кожен предмет і герметизуємо шурупи в плитці біля душу. Тримач для рушників не замінює поручень. Kohler прямо пише про це у своїй специфікації, тож не спирайтеся на нього. Поручень безпеки ставлять окремо: за стандартом ADA він має тримати 250 фунтів (113 кг).",
                      "Оплата після роботи."],
            "note": "Змішувачі, крани та труби не чіпаємо; це для ліцензованого сантехніка.",
        },
        "es": {
            "q": "¿Cuánto cuesta instalar toalleros, ganchos y una barra de cortina de baño?",
            "a": "Double Duty Crew instala un juego de baño de 2 a 4 piezas, como toalleros, ganchos y una barra de cortina, por $[W8], y taladrar en cerámica suma $[W8tile] por todo el juego, precio fijo sin necesidad de foto. Una sola pieza cuesta $[R1]. La visita mínima es $[MIN], así que el juego sin cerámica, o una sola pieza, sale en $[MIN] si es el único trabajo de la visita.",
            "steps": ["Compre los accesorios y díganos dónde va cada pieza. Una foto de la pared nos ayuda a llevar los anclajes correctos; sin ella el precio es el mismo.",
                      "Taymor, fabricante de accesorios de baño, sugiere el toallero a 36–48 pulgadas (91–122 cm) del piso, el portarrollos a 26 pulgadas (66 cm) del piso y 8 pulgadas (20 cm) por delante del inodoro, y el aro para toalla a 14–18 pulgadas (36–46 cm) sobre la encimera. Moen da un ejemplo para la ducha: con una cortina de 72 pulgadas (183 cm), una barra a 78 pulgadas (198 cm) la deja a unas 6 pulgadas (15 cm) del piso. Revise la ficha de su pieza, marque el lugar con cinta y ahí perforamos.",
                      "Vemos qué hay detrás de la superficie: cerámica, drywall, concreto o un montante, y elegimos los anclajes.",
                      "En cerámica taladramos con broca para cerámica a baja velocidad, en las juntas cuando el diseño lo permite, para evitar grietas.",
                      "Nivelamos y fijamos cada pieza, y sellamos alrededor de los tornillos en la cerámica cerca de la ducha. Un toallero no es una barra de apoyo. Kohler lo dice en su propia ficha técnica, así que no se apoye en él. La barra de seguridad es otro producto: según la norma ADA debe resistir 250 libras.",
                      "Paga después del trabajo."],
            "note": "No tocamos llaves, válvulas de ducha ni tuberías; eso es para un plomero con licencia.",
        },
    },
    {'slug': 'mount-tv-metal-studs-condo',
     'updated': '2027-01-02',
     'services': ['tv-mounting'],
     'sources': [('SANUS, steel stud kit manual', 'https://shop.sanus.com/assets/products/ssmk1/documents/SSMK1_manual_6901_002390.pdf')],
     'en': {'title': 'How to Mount a TV on Metal Studs in a Condo',
            'desc': 'Yes, with a flat or tilting mount and hardware made for steel studs. What the wall needs, what to avoid, and our price: a metal stud wall adds $[W1a].',
            'q': 'Can you mount a TV on metal studs?',
            'a': 'Yes, if the mount and its hardware are made for steel studs and the TV is within their weight limit. A flat or tilting mount is the safer choice, because an arm pulls on the wall. At '
                 'Double Duty Crew mounting one TV up to 55 inches on your mount is $[W1], 56-65 inches is $[W1L], and a metal-stud wall adds $[W1a].',
            'steps': ['Find out what the wall is. In condo towers here the outside walls are usually concrete or block, while the walls between rooms are often drywall on metal studs. Not sure? Send us '
                      'a photo of the wall.',
                      'Look at the stud and the drywall. SANUS, for its steel stud kit, asks for 2x4 studs of at least 25 gauge and drywall at least 1/2 inch thick on each side. Other makers set their '
                      'own limits.',
                      'Use the hardware the mount maker names for steel. The SANUS kit goes into the center of the studs, and its manual says it was not designed to be used in drywall alone. The kit '
                      'fits only the SANUS mounts listed in that manual.',
                      'Add up the weight: TV, mount and anything attached to them. SANUS says the wall must hold five times the weight of the TV and mount together, and it gives a separate limit for '
                      'each of its mounts.',
                      "Think twice about a full-motion arm, and check its maker's rule. SANUS does not recommend one in steel studs, because the studs can twist. Peerless-AV allows some of its arms "
                      'there, but only with its own metal stud wall plate and up to the weight printed for that arm. With no such part for your mount, choose a flat or tilting one, or a concrete wall.',
                      'Want a full-motion mount on metal studs? Send a photo of the wall and the mount model first. You pay after the job, and wall mounting has a 12-month guarantee.'],
            'note': "The numbers from SANUS are for its own kit, not for every mount. If the wall does not meet the maker's conditions, we suggest another wall or another mount."},
     'es': {'title': 'Instalar un TV en montantes metálicos en un condominio',
            'desc': 'Sí, con un soporte fijo o inclinable y herrajes para montantes metálicos. Qué necesita la pared, qué evitar y nuestro precio: suma $[W1a].',
            'q': '¿Se puede instalar un TV en montantes metálicos?',
            'a': 'Sí, si el soporte y sus herrajes están hechos para montantes metálicos y el TV no pasa del peso permitido. Un soporte fijo o inclinable es la opción más segura, porque un brazo tira de '
                 'la pared. En Double Duty Crew instalar un TV de hasta 55 pulgadas en su soporte cuesta $[W1], de 56 a 65 pulgadas $[W1L], y una pared con montantes metálicos suma $[W1a].',
            'steps': ['Averigüe de qué es la pared. En las torres de condominios de aquí las paredes exteriores suelen ser de concreto o bloque, y las que separan los cuartos son a menudo de drywall '
                      'sobre montantes metálicos. ¿No está seguro? Envíenos una foto de la pared.',
                      'Revise el montante y el drywall. Para su kit de montantes de acero, SANUS pide montantes 2x4 de calibre 25 como mínimo y drywall de al menos 1/2 pulgada (13 mm) en cada lado. '
                      'Otros fabricantes ponen sus propios límites.',
                      'Use los herrajes que el fabricante del soporte indica para acero. El kit de SANUS va en el centro de los montantes, y su manual dice que no fue diseñado para usarse solo en '
                      'drywall. El kit sirve únicamente para los soportes SANUS que figuran en ese manual.',
                      'Sume el peso: el TV, el soporte y lo que lleven sujeto. SANUS dice que la pared debe aguantar cinco veces el peso del TV y el soporte juntos, y da un límite distinto para cada uno '
                      'de sus soportes.',
                      'Piense dos veces antes de elegir un brazo articulado y revise la regla de su fabricante. SANUS no lo recomienda en montantes de acero, porque se pueden torcer. Peerless-AV permite '
                      'algunos de sus brazos, pero solo con su propia placa para montantes metálicos y hasta el peso indicado para ese brazo. Si su soporte no tiene esa pieza, elija uno fijo o '
                      'inclinable, o una pared de concreto.',
                      '¿Quiere un soporte articulado sobre montantes metálicos? Envíe primero una foto de la pared y el modelo del soporte. Usted paga después del trabajo, y la instalación en pared '
                      'tiene 12 meses de garantía.'],
            'note': 'Las cifras de SANUS son para su propio kit, no para cualquier soporte. Si la pared no cumple las condiciones del fabricante, le proponemos otra pared u otro soporte.'},
     'ru': {'title': 'Телевизор на гипсокартон с металлическим профилем',
            'desc': 'Можно, если кронштейн и крепёж рассчитаны на стальной профиль. Какой должна быть стена, чего избегать и цена: такая стена +$[W1a].',
            'q': 'Можно ли повесить телевизор на металлический профиль?',
            'a': 'Можно, если кронштейн и крепёж рассчитаны на стальной профиль, а телевизор не тяжелее, чем они допускают. Надёжнее фиксированный или наклонный кронштейн: выдвижная рука тянет стену на '
                 'себя. В Double Duty Crew монтаж одного телевизора до 55 дюймов на ваш кронштейн стоит $[W1], 56–65 дюймов $[W1L], стена на металлическом профиле +$[W1a].',
            'steps': ['Узнайте, какая у вас стена. В здешних башнях наружные стены обычно из бетона или блока, а стены между комнатами часто из гипсокартона на металлическом профиле. Не уверены? '
                      'Пришлите фото стены.',
                      'Проверьте профиль и гипсокартон. Для своего набора под стальной профиль SANUS требует стойки 2x4 толщиной не меньше 25 gauge и гипсокартон не тоньше 13 мм (1/2 дюйма) с каждой '
                      'стороны. У других производителей свои пределы.',
                      'Берите крепёж, который производитель кронштейна назвал для стали. Набор SANUS ставится по центру стоек, и в инструкции сказано, что он не предназначен для одного гипсокартона. '
                      'Подходит он только к кронштейнам SANUS из списка в этой инструкции.',
                      'Посчитайте вес: телевизор, кронштейн и всё, что на них висит. SANUS пишет, что стена должна выдерживать пятикратный вес телевизора вместе с кронштейном, и для каждого своего '
                      'кронштейна указывает отдельный предел.',
                      'Подумайте дважды насчёт выдвижного кронштейна и проверьте правило его производителя. SANUS не советует такие на стальном профиле: он может скрутиться. Peerless-AV разрешает '
                      'некоторые свои модели, но только со своей пластиной для металлического профиля и до веса, указанного для этой модели. Если для вашего кронштейна такой детали нет, берите '
                      'фиксированный или наклонный либо выбирайте бетонную стену.',
                      'Нужен поворотный кронштейн на металлическом профиле? Сначала пришлите фото стены и модель кронштейна. Оплата после работы, на монтаж на стену гарантия 12 месяцев.'],
            'note': 'Цифры SANUS относятся к её собственному набору, а не к любому кронштейну. Если стена не подходит под условия производителя, предложим другую стену или другой кронштейн.'},
     'uk': {'title': 'Телевізор на гіпсокартон з металевим профілем',
            'desc': 'Можна, якщо кронштейн і кріплення розраховані на сталевий профіль. Якою має бути стіна, чого уникати й ціна: така стіна +$[W1a].',
            'q': 'Чи можна повісити телевізор на металевий профіль?',
            'a': 'Можна, якщо кронштейн і кріплення розраховані на сталевий профіль, а телевізор не важчий, ніж вони допускають. Надійніший фіксований або похилий кронштейн: висувна рука тягне стіну на '
                 'себе. У Double Duty Crew монтаж одного телевізора до 55 дюймів на ваш кронштейн коштує $[W1], 56–65 дюймів $[W1L], стіна на металевому профілі +$[W1a].',
            'steps': ['Дізнайтеся, яка у вас стіна. У тутешніх вежах зовнішні стіни зазвичай з бетону або блока, а стіни між кімнатами часто з гіпсокартону на металевому профілі. Не впевнені? Надішліть '
                      'фото стіни.',
                      'Перевірте профіль і гіпсокартон. Для свого набору під сталевий профіль SANUS вимагає стійки 2x4 завтовшки не менше 25 gauge і гіпсокартон не тонший за 13 мм (1/2 дюйма) з кожного '
                      'боку. В інших виробників свої межі.',
                      'Беріть кріплення, яке виробник кронштейна назвав для сталі. Набір SANUS ставиться по центру стійок, і в інструкції сказано, що він не призначений для самого лише гіпсокартону. '
                      'Підходить він тільки до кронштейнів SANUS зі списку в цій інструкції.',
                      "Порахуйте вагу: телевізор, кронштейн і все, що на них висить. SANUS пише, що стіна має витримувати п'ятикратну вагу телевізора разом із кронштейном, і для кожного свого кронштейна "
                      'вказує окрему межу.',
                      'Подумайте двічі щодо висувного кронштейна й перевірте правило його виробника. SANUS не радить такі на сталевому профілі: він може скрутитися. Peerless-AV дозволяє деякі свої '
                      'моделі, але лише зі своєю пластиною для металевого профілю й до ваги, вказаної для цієї моделі. Якщо для вашого кронштейна такої деталі немає, беріть фіксований або похилий чи '
                      'обирайте бетонну стіну.',
                      'Потрібен поворотний кронштейн на металевому профілі? Спершу надішліть фото стіни й модель кронштейна. Оплата після роботи, на монтаж на стіну гарантія 12 місяців.'],
            'note': 'Цифри SANUS стосуються її власного набору, а не будь-якого кронштейна. Якщо стіна не відповідає умовам виробника, запропонуємо іншу стіну або інший кронштейн.'}},
    {'slug': 'tv-mount-height-bedroom',
     'updated': '2027-01-02',
     'services': ['tv-mounting'],
     'sources': [('Samsung, before you mount', 'https://news.samsung.com/za/what-you-need-to-know-when-youre-mounting-a-tv'),
                 ('Samsung, mounting height', 'https://www.samsung.com/us/support/answer/ANS10006945/'),
                 ('Samsung, wall mounting', 'https://www.samsung.com/uk/support/tv-audio-video/how-to-mount-a-samsung-tv/')],
     'en': {'title': 'Bedroom TV Height: Measure It From Your Pillow',
            'desc': 'Living room numbers do not fit a bed. Lie down, find your eye line, tape the outline, then drill. Mounting up to 55 inches starts at $[W1].',
            'q': 'How high should a TV be mounted in a bedroom?',
            'a': 'There is no single number for a bedroom. Samsung says eye level is different on a couch and in bed, and its 42 inches to the center is for someone on a standard couch. So measure from '
                 'your own pillow, tape the outline on the wall and check it before drilling. A mount that tilts helps when the TV has to hang high. Double Duty Crew mounts a TV up to 55 inches from '
                 '$[W1] and a 56-65 inch one from $[W1L], on your bracket.',
            'steps': ['Get into bed the way you really watch: with your usual pillows, lying back or sitting against the headboard. If two of you watch, check both sides.',
                      'Look straight ahead without lifting your chin and have someone mark that spot on the wall. That is your starting point for the center of the screen.',
                      'Tape the outline of the TV around the mark. If a dresser stands below and there is not enough room, Samsung suggests about 4 to 6 inches between the furniture and the TV. Its UK '
                      'guide asks for at least 10 cm (about 4 inches) of air on every side.',
                      'Check the outline from the pillow, and with the closet and bedroom doors open. If the TV ends up higher than your eye line, choose a mount that tilts down, and check the tilt in '
                      'its manual.',
                      'Look at the window. Samsung advises against hanging the TV directly facing it, because of glare.',
                      'Send us a photo with the tape on the wall, the TV model and the bracket model. We mount to your mark and level the TV.'],
            'note': 'Follow the manuals of both the TV and the mount. Samsung warns that a TV that is not mounted correctly may slide or fall and cause serious injury.'},
     'es': {'title': 'Altura del TV en el dormitorio: mida desde la almohada',
            'desc': 'Las medidas de la sala no sirven para la cama. Acuéstese, marque la altura de sus ojos y pruebe con cinta. Montaje hasta 55 pulgadas desde $[W1].',
            'q': '¿A qué altura se monta un TV en el dormitorio?',
            'a': 'No hay una medida única para el dormitorio. Samsung dice que la altura de los ojos no es la misma en el sofá que en la cama, y sus 42 pulgadas (107 cm) hasta el centro son para una '
                 'persona sentada en un sofá normal. Mida desde su almohada, marque el contorno con cinta y revíselo antes de perforar. Si el TV debe quedar alto, ayuda un soporte que se inclina. Double '
                 'Duty Crew monta un TV de hasta 55 pulgadas desde $[W1] y uno de 56 a 65 pulgadas desde $[W1L], en su soporte.',
            'steps': ['Acuéstese como ve la televisión de verdad: con sus almohadas de siempre, recostado o sentado contra la cabecera. Si la ven dos personas, revise los dos lados.',
                      'Mire al frente sin levantar la barbilla y pida que alguien marque ese punto en la pared. Es el punto de partida para el centro de la pantalla.',
                      'Marque con cinta el contorno del TV alrededor de ese punto. Si abajo hay una cómoda y falta espacio, Samsung sugiere dejar entre 4 y 6 pulgadas (10 a 15 cm) entre el mueble y el '
                      'TV. Su guía británica pide al menos 10 cm (unas 4 pulgadas) de aire por cada lado.',
                      'Revise el contorno desde la almohada y también con las puertas del clóset y del cuarto abiertas. Si el TV queda más alto que sus ojos, elija un soporte que se incline hacia abajo '
                      'y compruebe la inclinación en su manual.',
                      'Fíjese en la ventana. Samsung aconseja no colgar el TV justo frente a ella, por los reflejos.',
                      'Envíenos una foto con la cinta en la pared, el modelo del TV y el del soporte. Montamos según su marca y nivelamos el TV.'],
            'note': 'Siga los manuales del TV y del soporte. Samsung advierte que un TV mal montado puede deslizarse o caerse y causar lesiones graves.'},
     'ru': {'title': 'Высота телевизора в спальне: меряем от подушки',
            'desc': 'Цифры для гостиной в спальне не подходят. Лягте, отметьте уровень глаз, наклейте контур и только потом сверлите. До 55 дюймов от $[W1].',
            'q': 'На какой высоте вешать телевизор в спальне?',
            'a': 'Одной цифры для спальни нет. Samsung пишет, что уровень глаз на диване и в кровати разный, а её 42 дюйма (107 см) до центра экрана рассчитаны на человека на обычном диване. Поэтому '
                 'меряйте от своей подушки, наклейте контур на стену и проверьте его до сверления. Если телевизор приходится вешать высоко, поможет кронштейн с наклоном. Double Duty Crew вешает '
                 'телевизор до 55 дюймов от $[W1], 56–65 дюймов от $[W1L], на ваш кронштейн.',
            'steps': ['Лягте так, как смотрите на самом деле: с привычными подушками, полулёжа или сидя у изголовья. Если смотрите вдвоём, проверьте обе стороны кровати.',
                      'Посмотрите прямо, не поднимая подбородок, и попросите отметить эту точку на стене. От неё и считайте центр экрана.',
                      'Наклейте вокруг отметки контур телевизора. Если внизу стоит комод и места мало, Samsung советует оставить между мебелью и телевизором 4–6 дюймов (10–15 см). В её британской '
                      'инструкции просят не меньше 10 см воздуха с каждой стороны.',
                      'Проверьте контур с подушки, а ещё с открытыми дверями шкафа и комнаты. Если телевизор оказался выше уровня глаз, берите кронштейн с наклоном вниз и посмотрите угол в его '
                      'инструкции.',
                      'Учтите окно. Samsung не советует вешать телевизор прямо напротив него: будут блики.',
                      'Пришлите нам фото с контуром на стене, модель телевизора и модель кронштейна. Вешаем по вашей отметке и выставляем по уровню.'],
            'note': 'Следуйте инструкциям и телевизора, и кронштейна. Samsung предупреждает: неправильно закреплённый телевизор может соскользнуть или упасть и серьёзно травмировать.'},
     'uk': {'title': 'Висота телевізора в спальні: міряємо від подушки',
            'desc': 'Цифри для вітальні в спальні не підходять. Ляжте, позначте рівень очей, наклейте контур і лише тоді свердліть. До 55 дюймів від $[W1].',
            'q': 'На якій висоті вішати телевізор у спальні?',
            'a': 'Однієї цифри для спальні немає. Samsung пише, що рівень очей на дивані та в ліжку різний, а її 42 дюйми (107 см) до центру екрана розраховані на людину на звичайному дивані. Тож '
                 'міряйте від своєї подушки, наклейте контур на стіну й перевірте його до свердління. Якщо телевізор доводиться вішати високо, допоможе кронштейн із нахилом. Double Duty Crew вішає '
                 'телевізор до 55 дюймів від $[W1], 56–65 дюймів від $[W1L], на ваш кронштейн.',
            'steps': ["Ляжте так, як дивитеся насправді: зі звичними подушками, напівлежачи або сидячи біля узголів'я. Якщо дивитеся вдвох, перевірте обидва боки ліжка.",
                      'Подивіться прямо, не піднімаючи підборіддя, і попросіть позначити цю точку на стіні. Від неї й рахуйте центр екрана.',
                      'Наклейте навколо позначки контур телевізора. Якщо внизу стоїть комод і місця мало, Samsung радить лишити між меблями й телевізором 4–6 дюймів (10–15 см). У її британській '
                      'інструкції просять щонайменше 10 см повітря з кожного боку.',
                      'Перевірте контур із подушки, а ще з відчиненими дверима шафи й кімнати. Якщо телевізор опинився вище за рівень очей, беріть кронштейн із нахилом униз і подивіться кут у його '
                      'інструкції.',
                      'Зважте на вікно. Samsung не радить вішати телевізор прямо навпроти нього: будуть відблиски.',
                      'Надішліть нам фото з контуром на стіні, модель телевізора й модель кронштейна. Вішаємо за вашою позначкою і виставляємо за рівнем.'],
            'note': 'Дотримуйтеся інструкцій і телевізора, і кронштейна. Samsung попереджає: неправильно закріплений телевізор може зісковзнути або впасти й серйозно травмувати.'}},
    {'slug': 'ikea-kallax-wall-mount',
     'updated': '2027-01-02',
     'services': ['furniture-assembly'],
     'sources': [('IKEA, KALLAX buying guide, January 2026', 'https://www.ikea.com/us/en/files/pdf/9d/d5/9dd5cb95/kallax_jan_2026.pdf'),
                 ('IKEA, wall and screw guide', 'https://www.ikea.com/us/en/customer-service/creating-safer-homes-together-pub8fa27050/')],
     'en': {'title': 'IKEA KALLAX on the Wall: Which Sizes Can Hang',
            'desc': 'IKEA says which KALLAX sizes can hang and which it lists only for the floor. Two weight limits people mix up, and what your wall decides.',
            'q': 'Can you hang an IKEA KALLAX on the wall?',
            'a': 'Some sizes, yes. IKEA says the one-cube, 1x2, 2x2, 1x4 and 3x3 units can be hung on the wall. For the 2x4, 3x4, 4x4 and 5x5 it does not say so; those stand on the floor and must be '
                 'secured against tipping. How much a hung unit holds depends on your wall, IKEA says. Send Double Duty Crew the article number and a photo of the wall, and we will tell you first '
                 'whether we can hang it.',
            'steps': ['Find the article number on the label or the receipt, not just the number of cubes. Colors and years differ.',
                      'Check the size in inches. Can hang: about 16 x 16, 30 x 16, 30 x 30, 16 x 58 and 44 x 44. On the floor: 30 x 58, 44 x 58, 58 x 58 and 72 x 72. For the 44 x 44 only the buying '
                      'guide says so, with no wall limit, so check its instructions first.',
                      'Do not mix up two limits. 29 lb is for one shelf. For the whole hung unit IKEA lists other numbers: about 44 lb for the 30 x 30 and about 66 lb for the 16 x 58. Do not multiply 29 '
                      'by the number of cubes.',
                      'Find out what the wall is made of. IKEA says different walls need different hardware and sells it separately. Concrete, wood studs and metal studs are three different jobs.',
                      'Follow the instructions for your own unit. If you are not sure about the wall, IKEA says to seek professional advice.',
                      'Keeping it on the floor? Secure it to the wall anyway. We do that for $[S1] per piece; the visit minimum with furniture is $[MINF].'],
            'note': 'IKEA warns of a falling hazard: a hung unit must be securely anchored. A strap against tipping is not made to carry a unit on the wall.'},
     'es': {'title': 'IKEA KALLAX en la pared: qué tamaños se cuelgan',
            'desc': 'Qué tamaños de KALLAX permite colgar IKEA y cuáles ofrece solo para el piso. Dos límites de peso que se confunden y lo que decide su pared.',
            'q': '¿Se puede colgar un KALLAX de IKEA en la pared?',
            'a': 'Algunos tamaños, sí. IKEA indica que los módulos de un cubo, 1x2, 2x2, 1x4 y 3x3 se pueden colgar en la pared. De los de 2x4, 3x4, 4x4 y 5x5 no lo dice; esos van en el piso y deben '
                 'fijarse contra vuelcos. Cuánto peso aguanta un módulo colgado depende de la pared, según IKEA. Envíe a Double Duty Crew el número de artículo y una foto de la pared, y primero le '
                 'diremos si podemos colgarlo.',
            'steps': ['Busque el número de artículo en la etiqueta o el recibo, no solo la cantidad de cubos. Cambia según el color y el año.',
                      'Revise la medida en pulgadas. Se pueden colgar: unas 16 x 16, 30 x 16, 30 x 30, 16 x 58 y 44 x 44. En el piso: 30 x 58, 44 x 58, 58 x 58 y 72 x 72. Para el de 44 x 44 solo lo dice '
                      'la guía de compra, sin límite de peso en pared; revise antes sus instrucciones.',
                      'No confunda dos límites. 29 lb (13 kg) es para un estante. Para todo el módulo colgado IKEA da otros números: unas 44 lb (20 kg) para el de 30 x 30 y unas 66 lb (30 kg) para el de '
                      '16 x 58. No multiplique 29 por la cantidad de cubos.',
                      'Averigüe de qué es la pared. IKEA dice que cada tipo de pared pide herrajes distintos, que se venden aparte. El concreto, los montantes de madera y los de metal son tres trabajos '
                      'diferentes.',
                      'Siga las instrucciones de su módulo. Si tiene dudas sobre la pared, IKEA dice que consulte a un profesional.',
                      '¿Lo deja en el piso? Fíjelo a la pared de todos modos. Lo hacemos por $[S1] la pieza; la visita mínima con muebles es de $[MINF].'],
            'note': 'IKEA advierte del riesgo de caída: un módulo colgado debe quedar bien anclado. Una correa contra vuelcos no está hecha para sostener el módulo en la pared.'},
     'ru': {'title': 'IKEA KALLAX на стену: какие размеры можно вешать',
            'desc': 'Какие размеры KALLAX IKEA разрешает вешать, а какие предлагает только для пола. Два предела веса, которые путают, и что решает стена.',
            'q': 'Можно ли повесить стеллаж IKEA KALLAX на стену?',
            'a': 'Некоторые размеры можно. IKEA пишет, что на стену вешают модули на одну ячейку, 1x2, 2x2, 1x4 и 3x3. Про 2x4, 3x4, 4x4 и 5x5 она этого не пишет: они стоят на полу, и их нужно закрепить '
                 'от опрокидывания. Сколько выдержит висящий модуль, зависит от стены, говорит IKEA. Пришлите Double Duty Crew номер артикула и фото стены: сначала скажем, можем ли мы его повесить.',
            'steps': ['Найдите номер артикула на этикетке или в чеке, а не только число ячеек. У разных цветов и годов он разный.',
                      'Проверьте размер в дюймах. Можно вешать: примерно 16 x 16, 30 x 16, 30 x 30, 16 x 58 и 44 x 44. На полу: 30 x 58, 44 x 58, 58 x 58 и 72 x 72. Про 44 x 44 это сказано только в '
                      'каталоге, без предела веса на стене, поэтому сначала сверьтесь с его инструкцией.',
                      'Не путайте два предела. 29 фунтов (13 кг) — это на одну полку. Для всего висящего модуля IKEA даёт другие числа: около 44 фунтов (20 кг) для 30 x 30 и около 66 фунтов (30 кг) для '
                      '16 x 58. Умножать 29 на число ячеек нельзя.',
                      'Узнайте, из чего стена. IKEA пишет, что разным стенам нужен разный крепёж, и продаётся он отдельно. Бетон, деревянные стойки и металлические стойки — три разные работы.',
                      'Следуйте инструкции к своему модулю. Если в стене не уверены, IKEA советует обратиться к профессионалу.',
                      'Оставляете на полу? Всё равно закрепите его к стене. Мы делаем это за $[S1] за предмет; минимальный выезд с мебелью $[MINF].'],
            'note': 'IKEA предупреждает о риске падения: висящий модуль должен быть надёжно закреплён. Ремешок от опрокидывания не рассчитан на то, чтобы держать модуль на стене.'},
     'uk': {'title': 'IKEA KALLAX на стіну: які розміри можна вішати',
            'desc': 'Які розміри KALLAX IKEA дозволяє вішати, а які пропонує лише для підлоги. Дві межі ваги, які плутають, і що вирішує стіна.',
            'q': 'Чи можна повісити стелаж IKEA KALLAX на стіну?',
            'a': 'Деякі розміри можна. IKEA пише, що на стіну вішають модулі на одну комірку, 1x2, 2x2, 1x4 і 3x3. Про 2x4, 3x4, 4x4 і 5x5 вона цього не пише: вони стоять на підлозі, і їх треба '
                 'закріпити від перекидання. Скільки витримає підвішений модуль, залежить від стіни, каже IKEA. Надішліть Double Duty Crew номер артикулу й фото стіни: спершу скажемо, чи можемо ми його '
                 'повісити.',
            'steps': ['Знайдіть номер артикулу на етикетці або в чеку, а не лише кількість комірок. У різних кольорів і років він різний.',
                      'Перевірте розмір у дюймах. Можна вішати: приблизно 16 x 16, 30 x 16, 30 x 30, 16 x 58 і 44 x 44. На підлозі: 30 x 58, 44 x 58, 58 x 58 і 72 x 72. Про 44 x 44 це сказано лише в '
                      'каталозі, без межі ваги на стіні, тож спершу звірте з його інструкцією.',
                      'Не плутайте дві межі. 29 фунтів (13 кг) — це на одну полицю. Для всього підвішеного модуля IKEA дає інші числа: близько 44 фунтів (20 кг) для 30 x 30 і близько 66 фунтів (30 кг) '
                      'для 16 x 58. Множити 29 на кількість комірок не можна.',
                      "Дізнайтеся, з чого стіна. IKEA пише, що різним стінам потрібне різне кріплення, і продається воно окремо. Бетон, дерев'яні стійки й металеві стійки — три різні роботи.",
                      'Дотримуйтеся інструкції до свого модуля. Якщо не впевнені в стіні, IKEA радить звернутися до фахівця.',
                      'Лишаєте на підлозі? Усе одно закріпіть його до стіни. Ми робимо це за $[S1] за предмет; мінімальний виїзд із меблями $[MINF].'],
            'note': 'IKEA попереджає про ризик падіння: підвішений модуль має бути надійно закріплений. Ремінець від перекидання не розрахований на те, щоб тримати модуль на стіні.'}},
    {'slug': 'ikea-besta-wall-mount',
     'updated': '2027-01-02',
     'services': ['furniture-assembly'],
     'sources': [('IKEA, BESTA suspension rail, instructions', 'https://www.ikea.com/us/en/assembly_instructions/besta-suspension-rail-silver-color__AA-2246670-3-100.pdf'),
                 ('IKEA Sweden, load on the wall', 'https://www.ikea.com/se/en/customer-service/knowledge/articles/8ed747d6-c09b-4950-994b-de4c3cd1fb37.html')],
     'en': {'title': 'IKEA BESTÅ Wall Mount: Rails, Studs and Weight',
            'desc': 'One rail for a narrow frame, two for a wide one, none for the TV bench. What IKEA says about studs, ceiling gap and weight before you drill.',
            'q': 'How do you mount an IKEA BESTÅ on the wall?',
            'a': "With IKEA's own suspension rail: one for a frame 23⅝ inches wide, two for one 47¼ inches wide. The rail is sold separately and does not fit BESTÅ TV benches. IKEA says to attach it to "
                 'a wall stud and to leave at least 2 inches between the frame and the ceiling. How much it holds depends on the wall. Send Double Duty Crew the article numbers and a photo of the wall, '
                 'and we will tell you first whether we can hang it.',
            'steps': ['Check that you have a frame, not a TV bench. IKEA says its suspension rail cannot be used with BESTÅ TV benches.',
                      'Count the rails by width: one for 23⅝ inches, two for 47¼ inches. They are not in the box with the frame.',
                      'Measure up to the ceiling. The frame needs at least 2 inches of free space above it, or it cannot be put on the rail.',
                      'Find out what the wall is made of. The US product page speaks of wall studs. IKEA in Sweden says the brackets must suit your wall material and that the load also depends on how '
                      'the weight is spread and whether the wall is straight.',
                      'Do not plan the load from the label. The 44 lb per surface that IKEA gives is for a frame standing on the floor. For a hung frame it gives no single number.',
                      'After hanging, keep checking. IKEA says to check the fastenings regularly and tighten them when needed.'],
            'note': 'IKEA warns of a falling hazard: a hung frame must be securely anchored, and if you are uncertain, seek professional advice.'},
     'es': {'title': 'IKEA BESTÅ en la pared: rieles, montantes y peso',
            'desc': 'Un riel para el módulo angosto, dos para el ancho, ninguno para el mueble de TV. Lo que dice IKEA de montantes, techo y peso antes de perforar.',
            'q': '¿Cómo se cuelga un BESTÅ de IKEA en la pared?',
            'a': 'Con el riel de suspensión de IKEA: uno para la estructura de 23⅝ pulgadas (60 cm) de ancho y dos para la de 47¼ (120 cm). El riel se vende aparte y no sirve para los muebles de TV '
                 'BESTÅ. IKEA dice que se fije a un montante de la pared y que queden al menos 2 pulgadas (5 cm) hasta el techo. Cuánto aguanta depende de la pared. Envíe a Double Duty Crew los números '
                 'de artículo y una foto de la pared, y primero le diremos si podemos colgarlo.',
            'steps': ['Compruebe que tiene una estructura y no un mueble de TV. IKEA dice que su riel no se puede usar con los muebles de TV BESTÅ.',
                      'Cuente los rieles según el ancho: uno para 23⅝ pulgadas, dos para 47¼. No vienen en la caja de la estructura.',
                      'Mida hasta el techo. La estructura necesita al menos 2 pulgadas (5 cm) libres arriba; si no, no se puede montar en el riel.',
                      'Averigüe de qué es la pared. La página de IKEA en EE. UU. habla de montantes. IKEA en Suecia dice que los herrajes deben ser los adecuados para su pared y que la carga depende '
                      'también de cómo se reparte el peso y de si la pared está recta.',
                      'No calcule la carga por la etiqueta. Las 44 lb (20 kg) por superficie que da IKEA son para una estructura apoyada en el piso. Para una colgada no da un número único.',
                      'Después de colgarlo, siga revisando. IKEA dice que se comprueben las fijaciones con regularidad y se aprieten cuando haga falta.'],
            'note': 'IKEA advierte del riesgo de caída: una estructura colgada debe quedar bien anclada y, si tiene dudas, consulte a un profesional.'},
     'ru': {'title': 'IKEA BESTÅ на стену: рейки, стойки и вес',
            'desc': 'Одна рейка на узкий каркас, две на широкий, для тумбы под ТВ не подходит. Что IKEA пишет о стойках, потолке и весе до сверления.',
            'q': 'Как повесить шкаф IKEA BESTÅ на стену?',
            'a': 'На подвесную рейку самой IKEA: одна для каркаса шириной 23⅝ дюйма (60 см), две для 47¼ дюйма (120 см). Рейка продаётся отдельно и не подходит к тумбам под телевизор BESTÅ. IKEA пишет, '
                 'что её крепят к стойке в стене, а до потолка оставляют не меньше 2 дюймов (5 см). Сколько она выдержит, зависит от стены. Пришлите Double Duty Crew номера артикулов и фото стены: '
                 'сначала скажем, можем ли мы его повесить.',
            'steps': ['Проверьте, что у вас каркас, а не тумба под телевизор. IKEA пишет, что с тумбами BESTÅ эту рейку использовать нельзя.',
                      'Посчитайте рейки по ширине: одна на 23⅝ дюйма, две на 47¼. В коробке с каркасом их нет.',
                      'Измерьте расстояние до потолка. Над каркасом нужно не меньше 2 дюймов (5 см), иначе его не надеть на рейку.',
                      'Узнайте, из чего стена. На американской странице IKEA речь о стойках в стене. Шведская IKEA пишет, что крепёж должен подходить к вашей стене, а нагрузка зависит ещё и от того, как '
                      'распределён вес и ровная ли стена.',
                      'Не считайте нагрузку по этикетке. 44 фунта (20 кг) на поверхность IKEA указывает для каркаса, который стоит на полу. Для висящего одного числа она не даёт.',
                      'После монтажа проверяйте дальше. IKEA советует регулярно осматривать крепления и подтягивать их при необходимости.'],
            'note': 'IKEA предупреждает о риске падения: висящий каркас должен быть надёжно закреплён, а при сомнениях нужно обратиться к профессионалу.'},
     'uk': {'title': 'IKEA BESTÅ на стіну: рейки, стійки й вага',
            'desc': 'Одна рейка на вузький каркас, дві на широкий, для тумби під ТВ не підходить. Що IKEA пише про стійки, стелю й вагу до свердління.',
            'q': 'Як повісити шафу IKEA BESTÅ на стіну?',
            'a': 'На підвісну рейку самої IKEA: одна для каркаса завширшки 23⅝ дюйма (60 см), дві для 47¼ дюйма (120 см). Рейка продається окремо й не підходить до тумб під телевізор BESTÅ. IKEA пише, '
                 'що її кріплять до стійки в стіні, а до стелі лишають щонайменше 2 дюйми (5 см). Скільки вона витримає, залежить від стіни. Надішліть Double Duty Crew номери артикулів і фото стіни: '
                 'спершу скажемо, чи можемо ми її повісити.',
            'steps': ['Перевірте, що у вас каркас, а не тумба під телевізор. IKEA пише, що з тумбами BESTÅ цю рейку використовувати не можна.',
                      'Порахуйте рейки за шириною: одна на 23⅝ дюйма, дві на 47¼. У коробці з каркасом їх немає.',
                      'Виміряйте відстань до стелі. Над каркасом потрібно щонайменше 2 дюйми (5 см), інакше його не надіти на рейку.',
                      'Дізнайтеся, з чого стіна. На американській сторінці IKEA йдеться про стійки в стіні. Шведська IKEA пише, що кріплення має підходити до вашої стіни, а навантаження залежить ще й '
                      'від того, як розподілено вагу і чи рівна стіна.',
                      'Не рахуйте навантаження за етикеткою. 44 фунти (20 кг) на поверхню IKEA вказує для каркаса, який стоїть на підлозі. Для підвішеного одного числа вона не дає.',
                      'Після монтажу перевіряйте далі. IKEA радить регулярно оглядати кріплення й підтягувати їх за потреби.'],
            'note': 'IKEA попереджає про ризик падіння: підвішений каркас має бути надійно закріплений, а якщо є сумніви, треба звернутися до фахівця.'}},
    {'slug': 'blackout-curtains-sliding-glass-door',
     'updated': '2027-01-02',
     'services': ['tv-mounting'],
     'sources': [('IKEA, curtain rail buying guide, October 2025', 'https://www.ikea.com/us/en/files/pdf/95/0f/950fadc6/vidga_oct_2025.pdf'),
                 ('Post-Tensioning Institute', 'https://www.post-tensioning.org/education/ptapplications/repair.aspx')],
     'en': {'title': 'Blackout Curtains for a Sliding Glass Door: Sizes',
            'desc': 'How wide the rod should be, wall or ceiling, how many brackets and where light still gets in. Rod over a sliding door with curtains hung: $[W5L].',
            'q': 'How do you hang blackout curtains over a sliding glass door?',
            'a': "Take a rod wider than the door. IKEA's rule for fabric curtains is at least 6 inches past the opening on each side, so a 72-inch door needs about 84 inches and three brackets. Mount it "
                 'on the wall about 6 inches above the door, or on the ceiling to leave smaller gaps for light. Double Duty Crew hangs a rod over a sliding glass door, with the curtains, for $[W5L].',
            'steps': ['Measure the width of the whole door, both panels. Add at least 6 inches on each side. That covers the glass and lets the curtains open fully.',
                      'Choose wall or ceiling. IKEA says wall-mounted curtains usually sit about 6 inches above the opening. Ceiling-mounted ones can hang close to the glass and leave smaller gaps for '
                      'light.',
                      "Count the brackets by the length of the rod: two up to 55 inches, three from 55 to 110, four beyond that. That is IKEA's rule for a stable rod. Blackout fabric is often heavy, so "
                      'check the weight limit of your own rod too.',
                      'Look at the door handle. If it sticks out, the curtain needs more distance from the wall. For its own rails IKEA suggests the longer 4¾-inch bracket when a handle or sill gets in '
                      'the way.',
                      'Close the sides. The light that is left comes in around the edges. IKEA has corner pieces that bring the curtain back to the wall; some rods from other makers curve to the wall.',
                      'Ask your building before anyone drills the ceiling. Some towers have steel cables under tension inside the slab, and we do not drill there until the building confirms where it is '
                      'allowed. For a ceiling track, send us a photo first.'],
            'note': 'Curtains make a room much darker, but a rod on the wall still leaves some light at the top. No curtain replaces storm protection for the glass.'},
     'es': {'title': 'Cortinas blackout para puerta corrediza: medidas',
            'desc': 'Qué ancho debe tener la barra, pared o techo, cuántos soportes y por dónde entra luz. Barra sobre puerta corrediza, con cortinas: $[W5L].',
            'q': '¿Cómo se cuelgan cortinas blackout sobre una puerta corrediza de vidrio?',
            'a': 'Elija una barra más ancha que la puerta. La regla de IKEA para cortinas de tela es al menos 6 pulgadas (15 cm) más por cada lado, así que una puerta de 72 pulgadas (183 cm) pide unas '
                 '84 (213 cm) y tres soportes. Póngala en la pared, unas 6 pulgadas por encima de la puerta, o en el techo para que entre menos luz. Double Duty Crew instala una barra sobre una puerta '
                 'corrediza, con las cortinas colgadas, por $[W5L].',
            'steps': ['Mida el ancho de toda la puerta, con los dos paneles. Sume al menos 6 pulgadas (15 cm) por cada lado. Así se cubre el vidrio y las cortinas se abren del todo.',
                      'Elija pared o techo. IKEA dice que en la pared se colocan normalmente unas 6 pulgadas (15 cm) por encima del hueco. En el techo pueden quedar cerca del vidrio y dejan pasar menos '
                      'luz.',
                      'Cuente los soportes según el largo de la barra: dos hasta 55 pulgadas (140 cm), tres de 55 a 110 (280 cm) y cuatro si es más larga. Es la regla de IKEA para una barra estable. La '
                      'tela blackout suele pesar; revise también el límite de peso de su barra.',
                      'Mire la manija de la puerta. Si sobresale, la cortina necesita más distancia de la pared. Para sus propios rieles, IKEA sugiere el soporte largo de 4¾ pulgadas (12 cm) cuando '
                      'estorba una manija o un alféizar.',
                      'Cierre los lados. La luz que queda entra por los bordes. IKEA tiene piezas de esquina que llevan la cortina hasta la pared; algunas barras de otras marcas se curvan hacia ella.',
                      'Pregunte a su edificio antes de perforar el techo. Algunas torres tienen cables de acero tensados dentro de la losa, y ahí no perforamos hasta que el edificio confirme dónde se '
                      'permite. Para un riel de techo, envíenos primero una foto.'],
            'note': 'Las cortinas oscurecen mucho el cuarto, pero una barra en la pared todavía deja pasar algo de luz por arriba. Ninguna cortina reemplaza la protección del vidrio contra tormentas.'},
     'ru': {'title': 'Плотные шторы на раздвижную дверь: размеры',
            'desc': 'Какой ширины нужен карниз, стена или потолок, сколько опор и где останется свет. Карниз над раздвижной дверью со шторами: $[W5L].',
            'q': 'Как повесить шторы блэкаут на раздвижную стеклянную дверь?',
            'a': 'Берите карниз шире двери. Для тканевых штор IKEA советует запас не меньше 6 дюймов (15 см) с каждой стороны: для двери 72 дюйма (183 см) нужен карниз около 84 дюймов (213 см) и три '
                 'кронштейна. Вешайте на стену примерно на 6 дюймов выше двери или на потолок, тогда щели для света меньше. Double Duty Crew вешает карниз над раздвижной стеклянной дверью вместе со '
                 'шторами за $[W5L].',
            'steps': ['Измерьте ширину всей двери, обе створки. Прибавьте не меньше 6 дюймов (15 см) с каждой стороны. Так шторы закроют стекло и смогут полностью открываться.',
                      'Выберите стену или потолок. IKEA пишет, что на стене карниз обычно вешают примерно на 6 дюймов (15 см) выше проёма. С потолка шторы можно пустить близко к стеклу, и щели для света '
                      'будут меньше.',
                      'Посчитайте кронштейны по длине карниза: два до 55 дюймов (140 см), три от 55 до 110 (280 см), четыре, если длиннее. Это правило IKEA для устойчивого карниза. Ткань блэкаут часто '
                      'тяжёлая, поэтому проверьте и предел веса своего карниза.',
                      'Посмотрите на ручку двери. Если она выступает, шторе нужно больше места от стены. Для своих шин IKEA советует длинный кронштейн 4¾ дюйма (12 см), когда мешает ручка или '
                      'подоконник.',
                      'Закройте бока. Оставшийся свет идёт по краям. У IKEA есть угловые детали, которые подводят штору к стене; у других марок бывают карнизы, загнутые к стене.',
                      'Спросите в здании, прежде чем сверлить потолок. В некоторых башнях внутри плиты проходят натянутые стальные тросы, и мы не сверлим там, пока дом не подтвердит, где это можно. Для '
                      'потолочной шины сначала пришлите нам фото.'],
            'note': 'Со шторами в комнате станет намного темнее, но при карнизе на стене немного света останется сверху. Никакие шторы не заменяют защиту стекла от шторма.'},
     'uk': {'title': 'Щільні штори на розсувні двері: розміри',
            'desc': 'Якої ширини потрібен карниз, стіна чи стеля, скільки опор і де лишиться світло. Карниз над розсувними дверима зі шторами: $[W5L].',
            'q': 'Як повісити штори блекаут на розсувні скляні двері?',
            'a': 'Беріть карниз ширший за двері. Для тканинних штор IKEA радить запас щонайменше 6 дюймів (15 см) з кожного боку: для дверей 72 дюйми (183 см) потрібен карниз близько 84 дюймів (213 см) '
                 'і три кронштейни. Вішайте на стіну приблизно на 6 дюймів вище дверей або на стелю, тоді щілини для світла менші. Double Duty Crew вішає карниз над розсувними скляними дверима разом зі '
                 'шторами за $[W5L].',
            'steps': ['Виміряйте ширину всіх дверей, обидві стулки. Додайте щонайменше 6 дюймів (15 см) з кожного боку. Так штори закриють скло й зможуть повністю відкриватися.',
                      'Виберіть стіну чи стелю. IKEA пише, що на стіні карниз зазвичай вішають приблизно на 6 дюймів (15 см) вище прорізу. Зі стелі штори можна пустити близько до скла, і щілини для '
                      'світла будуть менші.',
                      'Порахуйте кронштейни за довжиною карниза: два до 55 дюймів (140 см), три від 55 до 110 (280 см), чотири, якщо довший. Це правило IKEA для стійкого карниза. Тканина блекаут часто '
                      'важка, тож перевірте й межу ваги свого карниза.',
                      'Подивіться на ручку дверей. Якщо вона виступає, шторі потрібно більше місця від стіни. Для своїх шин IKEA радить довгий кронштейн 4¾ дюйма (12 см), коли заважає ручка чи '
                      'підвіконня.',
                      'Закрийте боки. Світло, що лишилося, йде по краях. В IKEA є кутові деталі, які підводять штору до стіни; в інших марок бувають карнизи, загнуті до стіни.',
                      'Запитайте в будівлі, перш ніж свердлити стелю. У деяких вежах усередині плити проходять натягнуті сталеві троси, і ми не свердлимо там, доки будинок не підтвердить, де це можна. '
                      'Для стельової шини спершу надішліть нам фото.'],
            'note': 'Зі шторами в кімнаті стане значно темніше, але з карнизом на стіні трохи світла лишиться зверху. Жодні штори не замінюють захист скла від шторму.'}},
    {'slug': 'outlet-behind-tv',
     'updated': '2027-01-02',
     'services': ['tv-mounting'],
     'sources': [('Florida DBPR, what requires a license', 'https://ula.myfloridalicense.com/what-requires-a-license/'),
                 ('Florida DBPR, electrical contractors', 'https://www2.myfloridalicense.com/reg/documents/Electrical-Contractors-Brochure-English.pdf'),
                 ('SANUS, in-wall power kit manual', 'https://www.sanus.com/assets/products/elm805/documents/ELM805_B1_6901_002001_rev01.pdf'),
                 ('Legrand, Wiremold CordMate II', 'https://www.legrand.us/p/print/C210.pdf')],
     'en': {'title': 'Outlet Behind a TV: Where It Goes and Who Adds It',
            'desc': 'A new outlet is a job for an electrician, before the TV goes up. How to pick the spot, and what to do without one: a cord cover for $[W1d].',
            'q': 'Can a handyman put an outlet behind a wall-mounted TV?',
            'a': 'No. In Florida adding an outlet for pay takes a licensed electrical contractor. Double Duty Crew does no electrical work. Pick the TV and the mount first, have the electrician place '
                 "the outlet inside the TV's outline but clear of the mount, and then we hang the TV. Without a new outlet, we run the cord down the wall in a paintable cover to the outlet you already "
                 'have: $[W1d] for the work, with the TV.',
            'steps': ['Choose the TV and the mount first. Tape the outline of the TV on the wall at the height you want and mark where the wall plate will sit.',
                      'Look for the free spot inside the outline. SANUS, in the manual of its power kit, says the outlet plate should be hidden behind the TV and must not get in the way of the mount. We '
                      'found no single height in inches from a maker: it depends on your TV.',
                      'Hire a licensed electrical contractor for the outlet. The state says adding outlets needs an electrical license and that most such jobs typically require a permit, so check with '
                      'your building department. You can look up the license at MyFloridaLicense.com.',
                      'In a condo, ask the association before anyone opens a wall. Hours and approvals are different in every building.',
                      'Keep the order: electrician first, TV second. Then the plug can be reached and the plate does not land on top of the outlet.',
                      "No new outlet? A cord cover on the wall is the simple way. Legrand says its CordMate II is only for protecting cords and low-voltage cables, so the TV's own cord goes in it and "
                      'plugs into an existing outlet. It is not for new wiring.'],
            'note': 'Double Duty Crew mounts the TV and covers cords on the wall; you buy the cord cover. We do not add or move outlets and do not run power inside a wall.'},
     'es': {'title': 'Tomacorriente detrás del TV: dónde va y quién lo pone',
            'desc': 'Un tomacorriente nuevo es trabajo de electricista, antes de colgar el TV. Cómo elegir el lugar y la opción sin obra: canaleta por $[W1d].',
            'q': '¿Un handyman puede poner un tomacorriente detrás de un TV en la pared?',
            'a': 'No. En Florida, agregar un tomacorriente por pago requiere un contratista eléctrico con licencia. Double Duty Crew no hace trabajo eléctrico. Elija primero el TV y el soporte, pida al '
                 'electricista que ponga el tomacorriente dentro del contorno del TV, sin estorbar al soporte, y después colgamos el TV. Si no quiere uno nuevo, llevamos el cable por la pared en una '
                 'canaleta pintable hasta el tomacorriente que ya tiene: $[W1d] el trabajo, junto con el TV.',
            'steps': ['Elija primero el TV y el soporte. Marque con cinta el contorno del TV a la altura que quiere y señale dónde irá la placa del soporte.',
                      'Busque el espacio libre dentro del contorno. SANUS, en el manual de su kit de corriente, dice que la placa debe quedar oculta detrás del TV y no estorbar el montaje. No '
                      'encontramos una altura única de un fabricante: depende de su TV.',
                      'Contrate a un contratista eléctrico con licencia. El estado dice que agregar tomacorrientes requiere licencia y que la mayoría de estos trabajos normalmente necesita permiso; '
                      'consulte con el departamento de construcción. La licencia se puede verificar en MyFloridaLicense.com.',
                      'En un condominio, pregunte a la asociación antes de abrir una pared. Los horarios y las aprobaciones cambian en cada edificio.',
                      'Respete el orden: primero el electricista, después el TV. Así se alcanza el enchufe y la placa no queda encima del tomacorriente.',
                      '¿Sin tomacorriente nuevo? Lo sencillo es una canaleta sobre la pared. Legrand dice que su CordMate II es solo para proteger cordones y cables de bajo voltaje: el cable del propio '
                      'TV va dentro y se enchufa en un tomacorriente existente. No es para instalación nueva.'],
            'note': 'Double Duty Crew monta el TV y cubre los cables sobre la pared; la canaleta la compra usted. No agregamos ni movemos tomacorrientes y no pasamos corriente por dentro de la pared.'},
     'ru': {'title': 'Розетка за телевизором: где её ставить и кто это делает',
            'desc': 'Новую розетку ставит электрик, до того как повесят телевизор. Как выбрать место и что делать без неё: кабель-канал за $[W1d].',
            'q': 'Может ли мастер на час поставить розетку за телевизором на стене?',
            'a': 'Нет. Во Флориде за плату новую розетку добавляет только лицензированный электрик. Double Duty Crew электрику не делает. Сначала выберите телевизор и кронштейн, затем электрик ставит '
                 'розетку внутри контура телевизора, но не под кронштейном, а потом мы вешаем телевизор. Без новой розетки проводим шнур по стене в кабель-канале под покраску до вашей розетки: работа '
                 '$[W1d] вместе с телевизором.',
            'steps': ['Сначала выберите телевизор и кронштейн. Наклейте на стену контур телевизора на нужной высоте и отметьте, где будет пластина кронштейна.',
                      'Найдите свободное место внутри контура. SANUS в инструкции к своему набору питания пишет, что накладка розетки должна прятаться за телевизором и не мешать креплению. Единой высоты '
                      'в дюймах мы у производителей не нашли: она зависит от вашего телевизора.',
                      'Наймите лицензированного электрика. Штат пишет, что для добавления розеток нужна лицензия, а на большинство таких работ обычно требуется разрешение: уточните в строительном отделе '
                      'города. Лицензию можно проверить на MyFloridaLicense.com.',
                      'В кондо спросите ассоциацию, прежде чем вскрывать стену. Часы работ и согласования в каждом здании свои.',
                      'Соблюдайте порядок: сначала электрик, потом телевизор. Тогда до вилки можно достать, а пластина не окажется поверх розетки.',
                      'Без новой розетки? Самое простое — кабель-канал по стене. Legrand пишет, что её CordMate II предназначен только для защиты шнуров и слаботочных кабелей: в него кладут шнур самого '
                      'телевизора и включают в имеющуюся розетку. Для новой проводки он не подходит.'],
            'note': 'Double Duty Crew вешает телевизор и закрывает шнуры на стене, кабель-канал покупаете вы. Мы не добавляем и не переносим розетки и не ведём питание внутри стены.'},
     'uk': {'title': 'Розетка за телевізором: де її ставити і хто це робить',
            'desc': 'Нову розетку ставить електрик, до того як повісять телевізор. Як вибрати місце і що робити без неї: кабель-канал за $[W1d].',
            'q': 'Чи може майстер на годину поставити розетку за телевізором на стіні?',
            'a': 'Ні. У Флориді за плату нову розетку додає лише ліцензований електрик. Double Duty Crew електрику не робить. Спершу виберіть телевізор і кронштейн, потім електрик ставить розетку '
                 'всередині контуру телевізора, але не під кронштейном, а тоді ми вішаємо телевізор. Без нової розетки проводимо шнур по стіні в кабель-каналі під фарбування до вашої розетки: робота '
                 '$[W1d] разом із телевізором.',
            'steps': ['Спершу виберіть телевізор і кронштейн. Наклейте на стіну контур телевізора на потрібній висоті й позначте, де буде пластина кронштейна.',
                      'Знайдіть вільне місце всередині контуру. SANUS в інструкції до свого набору живлення пише, що накладка розетки має ховатися за телевізором і не заважати кріпленню. Єдиної висоти в '
                      'дюймах ми у виробників не знайшли: вона залежить від вашого телевізора.',
                      'Найміть ліцензованого електрика. Штат пише, що для додавання розеток потрібна ліцензія, а на більшість таких робіт зазвичай потрібен дозвіл: уточніть у будівельному відділі міста. '
                      'Ліцензію можна перевірити на MyFloridaLicense.com.',
                      'У кондо запитайте асоціацію, перш ніж відкривати стіну. Години робіт і погодження в кожній будівлі свої.',
                      'Дотримуйтеся порядку: спершу електрик, потім телевізор. Тоді до вилки можна дістатися, а пластина не опиниться поверх розетки.',
                      'Без нової розетки? Найпростіше — кабель-канал по стіні. Legrand пише, що її CordMate II призначений лише для захисту шнурів і слабкострумових кабелів: у нього кладуть шнур самого '
                      'телевізора й вмикають у наявну розетку. Для нової проводки він не підходить.'],
            'note': 'Double Duty Crew вішає телевізор і закриває шнури на стіні, кабель-канал купуєте ви. Ми не додаємо й не переносимо розетки і не ведемо живлення всередині стіни.'}},
    {'slug': 'anchor-furniture-concrete-wall',
     'updated': '2027-01-02',
     'services': ['furniture-assembly'],
     'sources': [('IKEA, wall and screw guide', 'https://www.ikea.com/us/en/customer-service/creating-safer-homes-together-pub8fa27050/'),
                 ('IKEA, PAX instructions', 'https://www.ikea.com/us/en/assembly_instructions/pax-wardrobe-frame-white__AA-1289393-10-100.pdf'),
                 ('IKEA, HEMNES instructions', 'https://www.ikea.com/us/en/assembly_instructions/hemnes-8-drawer-dresser-white-stain__AA-2406539-5-100.pdf')],
     'en': {'title': 'How to Anchor Furniture to a Concrete Wall',
            'desc': 'Use the restraint from the box, a hammer drill with a masonry bit, and a plug and screw made for solid walls. Or we do it: $[S1] a piece, 5 for $[S1x5].',
            'q': 'How do you anchor a dresser or wardrobe to a concrete wall?',
            'a': 'Use the anti-tip restraint that came with the furniture and fix it with a plug and screw made for solid walls, in a hole made with a hammer drill and a masonry bit. The screws for the '
                 'wall are often not in the box. Double Duty Crew does it for $[S1] per piece, or $[S1x5] for five. The visit minimum with furniture is $[MINF].',
            'steps': ['Check that the wall really is concrete. In condo towers here the outside walls are usually concrete or block, while walls between rooms are often drywall on metal studs, and those '
                      'need other hardware.',
                      'Ask your building when you may drill and whether any walls are off limits. Look for wiring and pipes before you make a hole.',
                      'Get the wall hardware. With one of its PAX frames IKEA says the screws and plugs for the wall are not included. For a solid wall it gives an example: an 8 mm (5/16 inch) plug with '
                      'a screw.',
                      'Drill. IKEA suggests a proper hammer drill with a masonry bit. Match the bit to the plug and clean the dust out of the hole.',
                      "Fix the restraint where the furniture's own instructions show, then pull on the piece. If anything moves, do it again.",
                      'Keep the rules for daily use. For the HEMNES 8-drawer dresser IKEA says never to put a TV on top and to keep the heaviest things in the lowest drawers.'],
            'note': 'An anchor lowers the risk of tip-over but does not remove it. Do not let children climb on drawers, doors or shelves.'},
     'es': {'title': 'Cómo anclar muebles a una pared de concreto',
            'desc': 'Con la sujeción de la caja, un rotomartillo con broca para mampostería y un taco para pared maciza. O lo hacemos por $[S1] la pieza, 5 por $[S1x5].',
            'q': '¿Cómo se ancla una cómoda o un clóset a una pared de concreto?',
            'a': 'Use la sujeción antivuelco que vino con el mueble y fíjela con un taco y un tornillo para pared maciza, en un agujero hecho con rotomartillo y broca para mampostería. Los tornillos '
                 'para la pared muchas veces no vienen en la caja. Double Duty Crew lo hace por $[S1] la pieza, o $[S1x5] por cinco. La visita mínima con muebles es de $[MINF].',
            'steps': ['Compruebe que la pared es de concreto. En las torres de condominios de aquí las paredes exteriores suelen ser de concreto o bloque, y las que separan los cuartos son a menudo de '
                      'drywall sobre montantes metálicos, que llevan otros herrajes.',
                      'Pregunte a su edificio cuándo se puede taladrar y si hay paredes prohibidas. Busque cables y tuberías antes de hacer el agujero.',
                      'Consiga los herrajes para la pared. En una de sus estructuras PAX, IKEA indica que los tornillos y tacos para la pared no están incluidos. Para una pared maciza da un ejemplo: un '
                      'taco de 8 mm (5/16 de pulgada) con tornillo.',
                      'Taladre. IKEA sugiere un buen rotomartillo con broca para mampostería. Use una broca de la medida del taco y saque el polvo del agujero.',
                      'Fije la sujeción donde lo muestran las instrucciones del mueble y después tire de él. Si algo se mueve, repita el trabajo.',
                      'Siga las reglas de uso diario. Para la cómoda HEMNES de 8 cajones, IKEA dice que nunca se ponga un TV encima y que lo más pesado vaya en los cajones de abajo.'],
            'note': 'El anclaje reduce el riesgo de vuelco, pero no lo elimina. No deje que los niños se suban a cajones, puertas ni estantes.'},
     'ru': {'title': 'Как закрепить мебель на бетонной стене',
            'desc': 'Нужны крепление из коробки, перфоратор со сверлом по камню и дюбель для сплошной стены. Или сделаем мы: $[S1] за предмет, 5 за $[S1x5].',
            'q': 'Как закрепить комод или шкаф на бетонной стене?',
            'a': 'Возьмите крепление от опрокидывания из комплекта мебели и закрепите его дюбелем с шурупом для сплошной стены. Отверстие делают перфоратором со сверлом по камню. Шурупов для стены в '
                 'коробке часто нет. Double Duty Crew сделает это за $[S1] за предмет или $[S1x5] за пять. Минимальный выезд с мебелью $[MINF].',
            'steps': ['Убедитесь, что стена действительно бетонная. В здешних башнях наружные стены обычно из бетона или блока, а стены между комнатами часто из гипсокартона на металлическом профиле, и '
                      'для них нужен другой крепёж.',
                      'Спросите в здании, когда можно сверлить и есть ли стены, которые сверлить нельзя. До сверления проверьте, нет ли там проводки и труб.',
                      'Подберите крепёж для стены. Для одного из каркасов PAX IKEA указывает, что шурупы и дюбели для стены в комплект не входят. Для сплошной стены она приводит пример: дюбель 8 мм '
                      '(5/16 дюйма) с шурупом.',
                      'Сверлите. IKEA советует хороший перфоратор со сверлом по камню. Сверло берите по размеру дюбеля, пыль из отверстия уберите.',
                      'Закрепите крепление там, где показывает инструкция мебели, и потяните мебель на себя. Если что-то шатается, переделайте.',
                      'Соблюдайте правила на каждый день. Для комода HEMNES с 8 ящиками IKEA пишет: никогда не ставить сверху телевизор, а самое тяжёлое держать в нижних ящиках.'],
            'note': 'Крепление снижает риск опрокидывания, но не убирает его совсем. Не давайте детям залезать на ящики, двери и полки.'},
     'uk': {'title': 'Як закріпити меблі на бетонній стіні',
            'desc': 'Потрібні кріплення з коробки, перфоратор зі свердлом по каменю й дюбель для суцільної стіни. Або зробимо ми: $[S1] за предмет, 5 за $[S1x5].',
            'q': 'Як закріпити комод або шафу на бетонній стіні?',
            'a': 'Візьміть кріплення від перекидання з комплекту меблів і закріпіть його дюбелем із шурупом для суцільної стіни. Отвір роблять перфоратором зі свердлом по каменю. Шурупів для стіни в '
                 "коробці часто немає. Double Duty Crew зробить це за $[S1] за предмет або $[S1x5] за п'ять. Мінімальний виїзд із меблями $[MINF].",
            'steps': ['Переконайтеся, що стіна справді бетонна. У тутешніх вежах зовнішні стіни зазвичай з бетону або блока, а стіни між кімнатами часто з гіпсокартону на металевому профілі, і для них '
                      'потрібне інше кріплення.',
                      'Запитайте в будівлі, коли можна свердлити і чи є стіни, які свердлити не можна. До свердління перевірте, чи немає там проводки й труб.',
                      'Підберіть кріплення для стіни. Для одного з каркасів PAX IKEA вказує, що шурупи й дюбелі для стіни до комплекту не входять. Для суцільної стіни вона наводить приклад: дюбель 8 мм '
                      '(5/16 дюйма) із шурупом.',
                      'Свердліть. IKEA радить хороший перфоратор зі свердлом по каменю. Свердло беріть за розміром дюбеля, пил з отвору приберіть.',
                      'Закріпіть кріплення там, де показує інструкція меблів, і потягніть меблі на себе. Якщо щось хитається, переробіть.',
                      'Дотримуйтеся правил на кожен день. Для комода HEMNES з 8 шухлядами IKEA пише: ніколи не ставити зверху телевізор, а найважче тримати в нижніх шухлядах.'],
            'note': 'Кріплення зменшує ризик перекидання, але не усуває його повністю. Не дозволяйте дітям залазити на шухляди, двері й полиці.'}},
    {'slug': 'mount-tv-plaster-wall-miami-beach',
     'updated': '2027-01-02',
     'services': ['tv-mounting'],
     'sources': [('National Park Service, Preservation Brief 21', 'https://home.nps.gov/orgs/1739/upload/preservation-brief-21-flat-plaster.pdf'),
                 ('Zircon, stud finders on plaster', 'https://uk.zircon.com/faq/zircon-stud-finders-work-lath-plaster-walls/'),
                 ('SANUS, LLL1 manual', 'https://www.sanus.com/assets/products/lll1/documents/LLL1_IM_250411.pdf'),
                 ('EPA, lead paint rule', 'https://www.epa.gov/lead/renovation-repair-and-painting-program-contractors')],
     'en': {'title': 'Can You Mount a TV on a Plaster Wall in Miami Beach?',
            'desc': 'Often yes, but it depends on what is behind the plaster: block, wood or metal. How to tell, which mounts say no, and what to send us before the visit.',
            'q': 'Can you mount a TV on a plaster wall in an older Miami Beach building?',
            'a': 'Often yes, but the plaster itself does not hold the TV. What matters is what is behind it: masonry, wood strips on studs, or metal mesh. Some mounts are not allowed on plaster over '
                 'lath at all. Send Double Duty Crew a photo of the wall and the TV model, and we tell you if it can be done and the price before we come.',
            'steps': ['Find out what is behind the plaster. In old buildings it was put straight onto masonry, or onto wood, metal or gypsum lath, says the National Park Service. The age of the building '
                      'does not tell you which one you have.',
                      'Do not trust a basic stud finder here. Zircon says its simple models are not recommended for plaster and lath. A metal scan can show the column of nails along a stud, but metal '
                      'mesh in the wall can hide it.',
                      "Read the wall page in your mount's manual. The SANUS LLL1 manual, for example, says not to install it into plaster and lath walls.",
                      'Look at the plaster. If it is loose, bowed or cracked, find the reason and repair it before anything heavy goes up.',
                      'If the building is from before 1978, ask about lead paint. EPA has rules for paid work that disturbs paint in such homes. Minor jobs up to six square feet of paint per room are an '
                      'exception.',
                      'Ask the building about drilling hours and walls you may not drill. Then send us the photos. You pay after the job, and wall mounting has a 12-month guarantee.'],
            'note': 'If the wall cannot hold the TV safely, we say so and suggest another wall or a stand.'},
     'es': {'title': '¿Se puede instalar un TV en una pared de yeso antigua?',
            'desc': 'Muchas veces sí, pero depende de lo que hay detrás del yeso: bloque, madera o metal. Cómo saberlo y qué enviarnos antes de la visita.',
            'q': '¿Se puede instalar un TV en una pared de yeso de un edificio antiguo de Miami Beach?',
            'a': 'Muchas veces sí, pero el yeso por sí solo no sostiene el TV. Importa lo que hay detrás: mampostería, listones de madera sobre montantes o malla metálica. Algunos soportes no se '
                 'permiten en yeso sobre listones. Envíe a Double Duty Crew una foto de la pared y el modelo del TV, y le decimos si se puede hacer y el precio antes de ir.',
            'steps': ['Averigüe qué hay detrás del yeso. En los edificios antiguos se aplicaba directamente sobre la mampostería o sobre una base de madera, metal o placa de yeso, según el Servicio de '
                      'Parques Nacionales. La edad del edificio no le dice cuál tiene usted.',
                      'No confíe en un detector de montantes básico. Zircon dice que sus modelos sencillos no se recomiendan para yeso sobre listones. Un detector de metal puede mostrar la columna de '
                      'clavos de un montante, pero una malla metálica en la pared puede ocultarla.',
                      'Lea en el manual de su soporte la página sobre paredes. El manual del SANUS LLL1, por ejemplo, dice que no se instale en paredes de yeso sobre listones.',
                      'Mire el estado del yeso. Si está suelto, abombado o agrietado, busque la causa y repárelo antes de colgar algo pesado.',
                      'Si el edificio es anterior a 1978, pregunte por la pintura con plomo. La EPA tiene reglas para trabajos pagados que afectan la pintura en esas viviendas. Los trabajos menores, de '
                      'hasta seis pies cuadrados de pintura por habitación, son una excepción.',
                      'Pregunte al edificio por el horario para taladrar y las paredes donde no se permite. Después envíenos las fotos. Usted paga después del trabajo, y la instalación en pared tiene 12 '
                      'meses de garantía.'],
            'note': 'Si la pared no puede sostener el TV con seguridad, se lo decimos y le proponemos otra pared o una base.'},
     'ru': {'title': 'Телевизор на старую штукатурку в Miami Beach: можно ли',
            'desc': 'Часто можно, но всё решает то, что за штукатуркой: блок, дерево или металл. Как это узнать и что прислать нам до визита.',
            'q': 'Можно ли повесить телевизор на оштукатуренную стену в старом доме Miami Beach?',
            'a': 'Часто можно, но сама штукатурка телевизор не держит. Важно, что за ней: кладка, деревянные рейки по стойкам или металлическая сетка. Некоторые кронштейны на штукатурку по рейкам '
                 'ставить нельзя. Пришлите Double Duty Crew фото стены и модель телевизора: до приезда скажем, можно ли это сделать, и назовём цену.',
            'steps': ['Узнайте, что за штукатуркой. В старых домах её клали прямо на кладку или на основу из деревянных реек, металла либо гипсовых листов, пишет Служба национальных парков США. По '
                      'возрасту дома основу не определить.',
                      'Не полагайтесь на простой искатель стоек. Zircon пишет, что его базовые модели не рекомендованы для штукатурки по рейкам. Поиск металла может показать ряд гвоздей вдоль стойки, но '
                      'металлическая сетка в стене способна его скрыть.',
                      'Прочитайте в инструкции кронштейна страницу о стенах. Например, в инструкции SANUS LLL1 сказано не ставить его на штукатурку по рейкам.',
                      'Осмотрите штукатурку. Если она отходит, вздулась или потрескалась, сначала найдите причину и почините, а потом вешайте тяжёлое.',
                      'Если дом построен до 1978 года, спросите про свинцовую краску. У EPA есть правила для платных работ, которые затрагивают краску в таких домах. Мелкие работы, до шести квадратных '
                      'футов краски на комнату, составляют исключение.',
                      'Спросите в здании, в какие часы можно сверлить и какие стены сверлить нельзя. Затем пришлите нам фото. Оплата после работы, на монтаж на стену гарантия 12 месяцев.'],
            'note': 'Если стена не удержит телевизор безопасно, так и скажем и предложим другую стену или подставку.'},
     'uk': {'title': 'Телевізор на стару штукатурку в Miami Beach: чи можна',
            'desc': 'Часто можна, але все вирішує те, що за штукатуркою: блок, дерево чи метал. Як це дізнатися і що надіслати нам до візиту.',
            'q': 'Чи можна повісити телевізор на оштукатурену стіну в старому будинку Miami Beach?',
            'a': "Часто можна, але сама штукатурка телевізор не тримає. Важливо, що за нею: кладка, дерев'яні рейки по стійках чи металева сітка. Деякі кронштейни на штукатурку по рейках ставити не "
                 'можна. Надішліть Double Duty Crew фото стіни й модель телевізора: до приїзду скажемо, чи можна це зробити, і назвемо ціну.',
            'steps': ["Дізнайтеся, що за штукатуркою. У старих будинках її клали просто на кладку або на основу з дерев'яних рейок, металу чи гіпсових листів, пише Служба національних парків США. За "
                      'віком будинку основу не визначити.',
                      'Не покладайтеся на простий шукач стійок. Zircon пише, що його базові моделі не рекомендовані для штукатурки по рейках. Пошук металу може показати ряд цвяхів уздовж стійки, але '
                      'металева сітка в стіні здатна його приховати.',
                      'Прочитайте в інструкції кронштейна сторінку про стіни. Наприклад, в інструкції SANUS LLL1 сказано не ставити його на штукатурку по рейках.',
                      'Огляньте штукатурку. Якщо вона відходить, здулася або потріскалася, спершу знайдіть причину й полагодьте, а потім вішайте важке.',
                      'Якщо будинок збудовано до 1978 року, запитайте про свинцеву фарбу. EPA має правила для платних робіт, які зачіпають фарбу в таких будинках. Дрібні роботи, до шести квадратних '
                      'футів фарби на кімнату, є винятком.',
                      'Запитайте в будівлі, у які години можна свердлити і які стіни свердлити не можна. Потім надішліть нам фото. Оплата після роботи, на монтаж на стіну гарантія 12 місяців.'],
            'note': 'Якщо стіна не втримає телевізор безпечно, так і скажемо й запропонуємо іншу стіну або підставку.'}},
    {'slug': 'how-high-to-hang-curtain-rods',
     'updated': '2027-01-02',
     'services': ['tv-mounting'],
     'sources': [('IKEA, curtain rod buying guide, July 2024', 'https://www.ikea.com/us/en/files/pdf/fb/62/fb62dedf/betydlig_racka_hugad_jul_2024.pdf'),
                 ('Bali, drapery measuring guide', 'https://www.baliblinds.com/globalassets/3.-documents/measuring-guides/bali-drapery-measuring-guide.pdf')],
     'en': {'title': 'How High to Hang Curtain Rods for 84, 96, 108 Inches',
            'desc': 'Rod height by curtain length: 85 inches for 84-inch curtains, 97 for 96, 109 for 108. One rod hung with curtains: $[W5], visit minimum $[MIN].',
            'q': 'How high should you hang a curtain rod?',
            'a': "About 6 inches above the window is IKEA's usual height for a rod on the wall. If you already have the curtains, let their length decide: for a hem about an inch off the floor, the rod "
                 'goes at about 85 inches for 84-inch curtains, 97 for 96-inch and 109 for 108-inch. Double Duty Crew hangs a rod with the curtains for $[W5] for the first window; the visit minimum is '
                 '$[MIN].',
            'steps': ['Measure from the floor to the top of the window, then to the ceiling. The rod has to fit between the two. Measure the floor at both ends of the window, because floors are not '
                      'always level.',
                      'Match the curtain. Curtain length plus one inch gives the height of the top of the rod: 84 inches makes 85, 90 makes 91, 96 makes 97, 108 makes 109. This works when the fabric '
                      'starts at the top of the rod.',
                      'Curtains on rings hang lower than the rod. Bali measures those from the bottom of the ring, so add the height of the ring. Hold one curtain up before anyone drills.',
                      'Check your ceiling. An 8-foot ceiling is 96 inches, so 96-inch curtains are too long for it unless you hem them; 84 or 90 fit. A 9-foot ceiling takes 96, and 108-inch curtains '
                      'need more than 9 feet.',
                      "No curtains yet? Pick the height first, then buy the length. Bali's minimum is 4 to 5 inches above the glass for a plain curtain rod and 6½ to 7 inches for a decorative pole.",
                      'Leave room at the sides too: IKEA asks for at least 6 inches past the window on each side for fabric curtains. For the wall, send us a photo. Above condo windows there is often '
                      'concrete, and we bring the drill and anchors for it.'],
            'note': 'A rod over 8 feet long or over a sliding glass door is $[W5L]. A rod hung higher than 8 feet is ladder work and adds $[LADDER] once per visit, so with 96-inch curtains count on it.'},
     'es': {'title': 'A qué altura colgar la barra de cortina: 84, 96 y 108',
            'desc': 'Altura de la barra según la cortina: 85 pulgadas para una de 84, 97 para 96, 109 para 108. Barra con cortinas: $[W5], visita mínima $[MIN].',
            'q': '¿A qué altura se cuelga la barra de la cortina?',
            'a': 'En la pared, lo habitual según IKEA es unas 6 pulgadas (15 cm) por encima de la ventana. Si ya tiene las cortinas, el largo decide: para que queden a una pulgada del piso, la barra va '
                 'a unas 85 pulgadas (216 cm) con cortinas de 84, a 97 (246 cm) con las de 96 y a 109 (277 cm) con las de 108. Double Duty Crew instala una barra con sus cortinas por $[W5] la primera '
                 'ventana; la visita mínima es de $[MIN].',
            'steps': ['Mida del piso al borde superior de la ventana y luego hasta el techo. La barra debe caber entre los dos. Mida en los dos extremos de la ventana, porque el piso no siempre está '
                      'nivelado.',
                      'Parta de la cortina. El largo más una pulgada da la altura de la parte superior de la barra: 84 da 85, 90 da 91, 96 da 97 y 108 da 109. Sirve cuando la tela empieza en lo alto de '
                      'la barra.',
                      'Con argollas, la cortina cuelga más abajo que la barra. Bali mide esas cortinas desde la parte inferior de la argolla, así que sume la altura de la argolla. Sostenga una cortina '
                      'en su lugar antes de perforar.',
                      'Revise el techo. Un techo de 8 pies mide 96 pulgadas (244 cm): las cortinas de 96 le quedan largas si no les hace el dobladillo; las de 84 o 90 caben. Con 9 pies caben las de 96, '
                      'y las de 108 necesitan más de 9 pies.',
                      '¿Aún no tiene cortinas? Elija primero la altura y después compre el largo. El mínimo de Bali es de 4 a 5 pulgadas (10 a 13 cm) sobre el vidrio para una barra sencilla y de 6½ a 7 '
                      '(17 a 18 cm) para una decorativa.',
                      'Deje espacio también a los lados: IKEA pide al menos 6 pulgadas (15 cm) más que la ventana por cada lado para cortinas de tela. Para la pared, envíenos una foto. Sobre las '
                      'ventanas de un condominio suele haber concreto, y llevamos el taladro y los anclajes para eso.'],
            'note': 'Una barra de más de 8 pies de largo o sobre una puerta corrediza de vidrio cuesta $[W5L]. Si la barra va a más de 8 pies de altura, se trabaja con escalera y se suman $[LADDER] una '
                    'vez por visita; con cortinas de 96 pulgadas, téngalo en cuenta.'},
     'ru': {'title': 'На какой высоте вешать карниз: по длине штор',
            'desc': 'Высота карниза по длине штор: 216 см для штор 84 дюйма, 246 для 96, 277 для 108. Карниз со шторами: $[W5], минимум выезда $[MIN].',
            'q': 'На какой высоте вешать карниз для штор?',
            'a': 'На стене карниз, по данным IKEA, обычно вешают примерно на 6 дюймов (15 см) выше окна. Если шторы уже куплены, решает их длина: чтобы низ был в дюйме от пола, карниз нужен на высоте '
                 'около 85 дюймов (216 см) для штор 84 дюйма, 97 (246 см) для 96 и 109 (277 см) для 108. Double Duty Crew вешает карниз вместе со шторами за $[W5] за первое окно; минимум выезда $[MIN].',
            'steps': ['Измерьте высоту от пола до верха окна, затем до потолка. Карниз должен поместиться между ними. Мерьте от пола с обоих краёв окна: пол не всегда ровный.',
                      'Считайте от шторы. Длина шторы плюс один дюйм (2,5 см) даёт высоту верха карниза: 84 дюйма дают 85, 90 дают 91, 96 дают 97, 108 дают 109. Это верно, когда ткань начинается от '
                      'верха карниза.',
                      'Шторы на кольцах висят ниже карниза. Bali мерит их от низа кольца, поэтому прибавьте высоту кольца. Прежде чем сверлить, приложите одну штору к стене.',
                      'Проверьте потолок. Потолок 8 футов это 96 дюймов (244 см): шторы 96 дюймов для него длинные, их придётся подшивать, а 84 или 90 подойдут. При потолке 9 футов подойдут шторы 96, а '
                      'для 108 нужно больше 9 футов.',
                      'Штор ещё нет? Сначала выберите высоту, потом покупайте длину. У Bali минимум 4–5 дюймов (10–13 см) над стеклом для простого карниза и 6½–7 (17–18 см) для декоративного.',
                      'Оставьте место и по бокам: для тканевых штор IKEA просит не меньше 6 дюймов (15 см) с каждой стороны окна. Пришлите фото стены. Над окнами в кондо часто бетон, дрель и анкеры для '
                      'него мы привезём.'],
            'note': 'Карниз длиннее 8 футов (2,4 м) или над раздвижной стеклянной дверью стоит $[W5L]. Если карниз висит выше 8 футов, это работа со стремянки: плюс $[LADDER] один раз за визит. Со '
                    'шторами 96 дюймов учитывайте эту доплату.'},
     'uk': {'title': 'На якій висоті вішати карниз: за довжиною штор',
            'desc': 'Висота карниза за довжиною штор: 216 см для штор 84 дюйми, 246 для 96, 277 для 108. Карниз зі шторами: $[W5], мінімум візиту $[MIN].',
            'q': 'На якій висоті вішати карниз для штор?',
            'a': 'На стіні карниз, за даними IKEA, зазвичай вішають приблизно на 6 дюймів (15 см) вище вікна. Якщо штори вже куплені, вирішує їхня довжина: щоб низ був за дюйм від підлоги, карниз '
                 'потрібен на висоті близько 85 дюймів (216 см) для штор 84 дюйми, 97 (246 см) для 96 і 109 (277 см) для 108. Double Duty Crew вішає карниз разом зі шторами за $[W5] за перше вікно; '
                 'мінімум візиту $[MIN].',
            'steps': ['Виміряйте висоту від підлоги до верху вікна, потім до стелі. Карниз має поміститися між ними. Міряйте від підлоги з обох країв вікна: підлога не завжди рівна.',
                      'Рахуйте від штори. Довжина штори плюс один дюйм (2,5 см) дає висоту верху карниза: 84 дюйми дають 85, 90 дають 91, 96 дають 97, 108 дають 109. Це правильно, коли тканина '
                      'починається від верху карниза.',
                      'Штори на кільцях висять нижче карниза. Bali міряє їх від низу кільця, тому додайте висоту кільця. Перш ніж свердлити, прикладіть одну штору до стіни.',
                      'Перевірте стелю. Стеля 8 футів це 96 дюймів (244 см): штори 96 дюймів для неї задовгі, їх доведеться підшивати, а 84 або 90 підійдуть. За стелі 9 футів підійдуть штори 96, а для '
                      '108 потрібно більше 9 футів.',
                      'Штор ще немає? Спершу оберіть висоту, потім купуйте довжину. У Bali мінімум 4–5 дюймів (10–13 см) над склом для простого карниза і 6½–7 (17–18 см) для декоративного.',
                      'Залиште місце й з боків: для тканинних штор IKEA просить щонайменше 6 дюймів (15 см) з кожного боку вікна. Надішліть фото стіни. Над вікнами в кондо часто бетон, дриль і анкери '
                      'для нього ми привеземо.'],
            'note': 'Карниз довший за 8 футів (2,4 м) або над розсувними скляними дверима коштує $[W5L]. Якщо карниз висить вище 8 футів, це робота з драбини: плюс $[LADDER] один раз за візит. Зі '
                    'шторами 96 дюймів враховуйте цю доплату.'}},
    {'slug': 'soundbar-distance-below-tv',
     'updated': '2027-01-02',
     'services': ['tv-mounting'],
     'sources': [('Sonos Arc Ultra', 'https://www.sonos.com/en-us/guides/arcultra'),
                 ('Sonos Beam', 'https://www.sonos.com/en-us/guides/sonos-pro/beam'),
                 ('Bose Smart Soundbar', 'https://support.bose.com/article/ssb-soundbar-speaker-placement-and-positioning'),
                 ('Samsung Australia', 'https://www.samsung.com/au/support/tv-audio-video/installing-wall-mount-soundbar/'),
                 ('SANUS SA405', 'https://www.sanus.com/assets/products/sa405/documents/SA405_6901_602051.pdf')],
     'en': {'title': 'How Far Below the TV to Mount a Soundbar',
            'desc': 'The gap by brand: Sonos Arc Ultra and Bose 4 inches, Samsung 2, Sonos Beam 1. Wall or TV bracket. Soundbar with your TV mounting: $[W1c].',
            'q': 'How far below the TV should a soundbar be mounted?',
            'a': 'Between 1 and 4 inches, depending on the model. Sonos asks for at least 4 inches between the TV and an Arc Ultra, and 1 inch above a Beam. Bose asks for at least 4 inches for its Smart '
                 'Soundbar, Samsung for at least 2. Your own manual decides. Double Duty Crew mounts a soundbar for $[W1c] in the same visit as your TV; on its own, the visit minimum of $[MIN] applies.',
            'steps': ['Find the gap for your model. A soundbar with speakers on top needs that space open: Bose says not to block them.',
                      'Leave room at the ends. Sonos wants at least 1 foot from each end of an Arc Ultra or a Beam to a wall or anything else in the way.',
                      'Do not confuse the soundbar with its bracket. For the Arc Ultra, the top of the wall bracket goes 5.5 inches below the TV, so that the soundbar itself ends up at least 4 inches '
                      'below.',
                      'Plan the height together with the TV. Add the gap and the height of the soundbar below the screen, then see what is left above the console. Too little? Raise the TV a bit or stand '
                      'the soundbar on the console.',
                      'Choose the wall or the TV. On the wall the soundbar stays put. A bracket that hangs it from the TV mount moves with the screen, which suits a full-motion arm. SANUS limits its '
                      'SA405 to a 15-pound soundbar, and everything together must stay under the limit of your TV mount.',
                      'Use the bracket made for your soundbar and anchors made for your wall. Samsung says to check that the wall can hold the weight, and to connect the cables before the soundbar goes '
                      'up. Keep hanging cables away from children: a pull can bring it down.'],
            'note': 'Buy the soundbar bracket yourself, it is often sold separately. We plug the soundbar into an outlet you already have; a new outlet is work for an electrician.'},
     'es': {'title': 'A qué distancia del TV se instala la barra de sonido',
            'desc': 'Distancia por marca: Sonos Arc Ultra y Bose 4 pulgadas, Samsung 2, Sonos Beam 1. En la pared o en el TV. Junto con su TV: $[W1c].',
            'q': '¿A qué distancia debajo del TV se instala la barra de sonido?',
            'a': 'Entre 1 y 4 pulgadas (2,5 a 10 cm), según el modelo. Sonos pide al menos 4 pulgadas entre el TV y una Arc Ultra, y 1 pulgada libre encima de una Beam. Bose pide al menos 4 para su '
                 'Smart Soundbar y Samsung al menos 2. Decide el manual de la suya. Double Duty Crew instala la barra de sonido por $[W1c] en la misma visita que el TV; si es el único trabajo, se aplica '
                 'la visita mínima de $[MIN].',
            'steps': ['Busque la distancia de su modelo. Una barra con parlantes en la parte de arriba necesita ese espacio libre: Bose pide no taparlos.',
                      'Deje espacio a los lados. Sonos pide al menos 1 pie (30 cm) entre cada extremo de una Arc Ultra o una Beam y la pared u otro obstáculo.',
                      'No confunda la barra con su soporte. En la Arc Ultra, la parte superior del soporte de pared va 5,5 pulgadas (14 cm) debajo del TV, para que la barra quede al menos 4 pulgadas (10 '
                      'cm) debajo.',
                      'Calcule la altura junto con el TV. Debajo de la pantalla sume la separación y el alto de la barra, y vea cuánto queda sobre el mueble. ¿Queda poco? Suba un poco el TV o ponga la '
                      'barra sobre el mueble.',
                      'Elija la pared o el TV. En la pared, la barra queda fija. Un soporte que la cuelga del soporte del TV se mueve con la pantalla, útil con un brazo articulado. SANUS limita su SA405 '
                      'a una barra de 15 libras (6,8 kg), y todo junto debe pesar menos que el límite del soporte del TV.',
                      'Use el soporte hecho para su barra y los anclajes para su pared. Samsung pide comprobar que la pared aguante el peso y conectar los cables antes de colgar la barra. Mantenga los '
                      'cables lejos de los niños: un tirón puede hacerla caer.'],
            'note': 'El soporte de la barra lo compra usted; a menudo se vende por separado. La conectamos a un tomacorriente que ya tenga; uno nuevo es trabajo de un electricista.'},
     'ru': {'title': 'На каком расстоянии от телевизора вешать саундбар',
            'desc': 'Зазор по маркам: Sonos Arc Ultra и Bose 10 см, Samsung 5, Sonos Beam 2,5. На стену или на кронштейн ТВ. Вместе с телевизором: $[W1c].',
            'q': 'На каком расстоянии под телевизором вешать саундбар?',
            'a': 'От 1 до 4 дюймов (2,5–10 см), зависит от модели. Sonos просит не меньше 4 дюймов между телевизором и Arc Ultra и 1 дюйм над Beam. Bose для Smart Soundbar просит не меньше 4 дюймов, '
                 'Samsung не меньше 2. Решает инструкция к вашей модели. Double Duty Crew вешает саундбар за $[W1c] в один визит с телевизором; если это единственная работа, действует минимум выезда '
                 '$[MIN].',
            'steps': ['Найдите зазор для своей модели. Если динамики сверху, место над ними должно быть свободно: Bose просит их не закрывать.',
                      'Оставьте место по бокам. Sonos просит не меньше 1 фута (30 см) от каждого края Arc Ultra или Beam до стены или другого препятствия.',
                      'Не путайте саундбар с его кронштейном. У Arc Ultra верх настенного кронштейна ставят на 5,5 дюйма (14 см) ниже телевизора, тогда сам саундбар будет не ближе 4 дюймов (10 см).',
                      'Считайте высоту вместе с телевизором. Под экраном сложите зазор и высоту саундбара и посмотрите, сколько остаётся до тумбы. Мало? Поднимите телевизор чуть выше или поставьте '
                      'саундбар на тумбу.',
                      'Выберите: стена или телевизор. На стене саундбар неподвижен. Если подвесить его к кронштейну телевизора, он поворачивается вместе с экраном, это удобно с поворотным кронштейном. '
                      'SANUS допускает для SA405 саундбар до 15 фунтов (6,8 кг), а общий вес должен быть меньше предела кронштейна телевизора.',
                      'Берите кронштейн для своего саундбара и анкеры для своей стены. Samsung просит убедиться, что стена выдержит вес, и подключить кабели до подвески. Уберите кабели от детей: если '
                      'потянуть, саундбар может упасть.'],
            'note': 'Кронштейн для саундбара покупаете вы, его часто продают отдельно. Подключаем к розетке, которая уже есть; новая розетка это работа электрика.'},
     'uk': {'title': 'На якій відстані від телевізора вішати саундбар',
            'desc': 'Відстань за марками: Sonos Arc Ultra і Bose 10 см, Samsung 5, Sonos Beam 2,5. На стіну чи на кронштейн ТВ. Разом із телевізором: $[W1c].',
            'q': 'На якій відстані під телевізором вішати саундбар?',
            'a': 'Від 1 до 4 дюймів (2,5–10 см), залежить від моделі. Sonos просить щонайменше 4 дюйми між телевізором і Arc Ultra та 1 дюйм над Beam. Bose для Smart Soundbar просить щонайменше 4 дюйми, '
                 'Samsung щонайменше 2. Вирішує інструкція до вашої моделі. Double Duty Crew вішає саундбар за $[W1c] в один візит із телевізором; якщо це єдина робота, діє мінімум візиту $[MIN].',
            'steps': ['Знайдіть відстань для своєї моделі. Якщо динаміки зверху, місце над ними має бути вільним: Bose просить їх не закривати.',
                      'Залиште місце з боків. Sonos просить щонайменше 1 фут (30 см) від кожного краю Arc Ultra або Beam до стіни чи іншої перешкоди.',
                      'Не плутайте саундбар із його кронштейном. У Arc Ultra верх настінного кронштейна ставлять на 5,5 дюйма (14 см) нижче телевізора, тоді сам саундбар буде не ближче 4 дюймів (10 см).',
                      'Рахуйте висоту разом із телевізором. Під екраном складіть відстань і висоту саундбара та подивіться, скільки лишається до тумби. Мало? Підніміть телевізор трохи вище або поставте '
                      'саундбар на тумбу.',
                      'Оберіть: стіна чи телевізор. На стіні саундбар нерухомий. Якщо підвісити його до кронштейна телевізора, він повертається разом з екраном, це зручно з поворотним кронштейном. SANUS '
                      'допускає для SA405 саундбар до 15 фунтів (6,8 кг), а загальна вага має бути меншою за межу кронштейна телевізора.',
                      'Беріть кронштейн для свого саундбара й анкери для своєї стіни. Samsung просить переконатися, що стіна витримає вагу, і під’єднати кабелі до підвішування. Приберіть кабелі від '
                      'дітей: якщо потягнути, саундбар може впасти.'],
            'note': 'Кронштейн для саундбара купуєте ви, його часто продають окремо. Підключаємо до розетки, яка вже є; нова розетка це робота електрика.'}},
    {'slug': 'tv-mount-loose-tilting-forward',
     'updated': '2027-01-02',
     'services': ['tv-mounting'],
     'sources': [('SANUS VLF828 manual', 'https://www.sanus.com/assets/products/vlf828/documents/VLF828_IM_240926.pdf'),
                 ('SANUS VLT7 manual', 'https://www.sanus.com/assets/products/vlt7/documents/VLT7_B2_IM_230313.pdf'),
                 ('SANUS VML41 manual', 'https://www.sanus.com/assets/products/vml41/documents/VML41_6901_002447.pdf')],
     'en': {'title': 'TV Mount Loose or Tilting Forward: What to Check',
            'desc': 'Is it the tilt screw or the wall? How to tell, what you can tighten yourself and when the TV has to come down. Remounting is priced by photo.',
            'q': 'Why is my TV mount loose or tilting forward?',
            'a': 'Look at the wall first. If the plate stays tight to the wall and only the screen drops forward, the tilt tension is usually too low, and many mounts have a knob or screw for it. If the '
                 'plate moves, or a gap has opened between it and the wall, the anchors are letting go: keep people away from the TV and have it taken down. Send Double Duty Crew two photos, and we '
                 'price the repair before we come.',
            'steps': ['Look from the side without pulling on the TV. Is the wall plate flat against the wall all around? New cracks, dust under the mount or a gap mean a wall problem, not a tilt '
                      'problem.',
                      'The plate is firm, but the screen drops? SANUS says a TV should move easily and then stay in place. On its VLF828 and VLT7 mounts you turn the tilt tension knob. On another brand, '
                      'look for the tilt screw in your manual.',
                      'The screen is crooked? Many mounts have a leveling screw, but the way to use it differs. On the VLF828 one screw is loosened first and must be tightened again, because it holds '
                      'the TV on the arm. On the VML41 the TV comes off before leveling.',
                      'The TV shifts or lifts off its rail? Check the lock. The VML41 has a safety latch that must be locked so that the TV stays on the wall plate.',
                      'The plate is loose? Do not just tighten the same bolts: if the anchor has torn the drywall, it will not hold again. SANUS says drywall alone will not hold the weight of a TV, and '
                      'the wall must support five times the weight of the TV and the mount together.',
                      'Send us a photo of the whole TV and one from the side, with the gap if there is one, plus the TV size and the wall type. Two of us take the TV down, look at what is behind the '
                      'plate and mount it again on studs or in concrete.'],
            'note': 'For comparison, mounting a TV up to 55 inches on your bracket is $[W1] on wood studs, and concrete, block or metal studs add $[W1a]. Never use damaged mount parts again; ask the '
                    'maker for new ones.'},
     'es': {'title': 'Soporte de TV flojo o inclinado: qué revisar',
            'desc': '¿Es el tornillo de inclinación o la pared? Cómo saberlo, qué puede apretar usted y cuándo hay que bajar el TV. El precio lo damos por foto.',
            'q': '¿Por qué el soporte de mi TV está flojo o se inclina hacia adelante?',
            'a': 'Mire primero la pared. Si la placa sigue firme contra la pared y solo cae la pantalla, lo más común es que falte tensión en la inclinación, y muchos soportes tienen una perilla o un '
                 'tornillo para eso. Si la placa se mueve o se separó de la pared, los anclajes están cediendo: aleje a las personas del TV y haga que lo bajen. Envíe dos fotos a Double Duty Crew y le '
                 'damos el precio antes de ir.',
            'steps': ['Mire de lado, sin tirar del TV. ¿La placa está pegada a la pared en todo el borde? Grietas nuevas, polvo debajo del soporte o una separación indican un problema de pared, no de '
                      'inclinación.',
                      '¿La placa está firme, pero la pantalla cae? SANUS dice que el TV debe moverse con facilidad y luego quedarse en su lugar. En sus soportes VLF828 y VLT7 se gira la perilla de '
                      'tensión. En otra marca, busque en su manual el tornillo de inclinación.',
                      '¿La pantalla está torcida? Muchos soportes tienen un tornillo de nivelación, pero cada uno se usa distinto. En el VLF828 primero se afloja un tornillo que después hay que apretar '
                      'otra vez, porque sujeta el TV al brazo. En el VML41 se quita el TV antes de nivelar.',
                      '¿El TV se corre o se levanta del riel? Revise el seguro. El VML41 tiene un seguro que debe quedar cerrado para que el TV no salga de la placa.',
                      '¿La placa está floja? No basta con apretar los mismos pernos: si el anclaje rompió el drywall, no volverá a sostener. SANUS advierte que el drywall solo no aguanta el peso de un '
                      'TV y que la pared debe soportar cinco veces el peso del TV y el soporte juntos.',
                      'Envíenos una foto de todo el TV y otra de lado, con la separación si la hay, además del tamaño del TV y el tipo de pared. Entre dos bajamos el TV, vemos qué hay detrás de la placa '
                      'y lo montamos de nuevo en montantes o en concreto.'],
            'note': 'Como referencia, montar un TV de hasta 55 pulgadas en su soporte cuesta $[W1] en montantes de madera; concreto, bloque o montantes metálicos suman $[W1a]. No vuelva a usar piezas '
                    'dañadas del soporte; pida otras al fabricante.'},
     'ru': {'title': 'Кронштейн телевизора шатается или клонится вперёд',
            'desc': 'Дело в винте наклона или в стене? Как понять, что можно подтянуть самому и когда телевизор пора снимать. Цену назовём по фото.',
            'q': 'Почему кронштейн телевизора шатается или экран клонится вперёд?',
            'a': 'Сначала посмотрите на стену. Если пластина плотно прижата к стене, а вниз клонится только экран, чаще всего ослабла регулировка наклона, для неё у многих кронштейнов есть ручка или '
                 'винт. Если пластина двигается или между ней и стеной появилась щель, крепёж выходит из стены: не подпускайте людей к телевизору, его нужно снять. Пришлите в Double Duty Crew два фото, '
                 'цену назовём до приезда.',
            'steps': ['Посмотрите сбоку, не тяните за телевизор. Пластина прилегает к стене по всему краю? Новые трещины, пыль под кронштейном или щель говорят о проблеме в стене, а не в наклоне.',
                      'Пластина держится, а экран опускается? SANUS пишет, что телевизор должен легко двигаться и затем оставаться на месте. У её кронштейнов VLF828 и VLT7 для этого подкручивают ручку '
                      'натяжения. У другой марки найдите винт наклона в инструкции.',
                      'Экран висит криво? У многих кронштейнов есть винт выравнивания, но порядок у всех разный. У VLF828 сначала ослабляют один винт, а потом обязательно затягивают: он держит телевизор '
                      'на рычаге. У VML41 перед выравниванием телевизор снимают.',
                      'Телевизор сдвигается или приподнимается на планке? Проверьте защёлку. У VML41 она должна быть закрыта, чтобы телевизор не сошёл с пластины.',
                      'Шатается сама пластина? Просто подтянуть те же болты мало: если анкер порвал гипсокартон, он больше не удержит. SANUS предупреждает, что один гипсокартон не выдержит вес '
                      'телевизора, а стена должна держать впятеро больше, чем весят телевизор и кронштейн вместе.',
                      'Пришлите фото телевизора целиком и сбоку, со щелью, если она есть, а также диагональ и тип стены. Мы вдвоём снимем телевизор, посмотрим, что за пластиной, и закрепим его заново в '
                      'стойки или в бетон.'],
            'note': 'Для сравнения: монтаж телевизора до 55 дюймов на ваш кронштейн стоит $[W1] на деревянных стойках, бетон, блок или металлические стойки добавляют $[W1a]. Повреждённые детали '
                    'кронштейна больше не используйте, запросите новые у производителя.'},
     'uk': {'title': 'Кронштейн телевізора хитається чи хилиться вперед',
            'desc': 'Річ у гвинті нахилу чи в стіні? Як зрозуміти, що можна підтягнути самому і коли телевізор час знімати. Ціну назвемо за фото.',
            'q': 'Чому кронштейн телевізора хитається або екран хилиться вперед?',
            'a': 'Спершу подивіться на стіну. Якщо пластина щільно притиснута до стіни, а вниз хилиться лише екран, найчастіше ослабло регулювання нахилу, для нього в багатьох кронштейнів є ручка або '
                 'гвинт. Якщо пластина рухається або між нею і стіною з’явилася щілина, кріплення виходить зі стіни: не підпускайте людей до телевізора, його треба зняти. Надішліть у Double Duty Crew '
                 'два фото, ціну назвемо до приїзду.',
            'steps': ['Подивіться збоку, не тягніть за телевізор. Пластина прилягає до стіни по всьому краю? Нові тріщини, пил під кронштейном або щілина вказують на проблему в стіні, а не в нахилі.',
                      'Пластина тримається, а екран опускається? SANUS пише, що телевізор має легко рухатися, а потім лишатися на місці. У її кронштейнів VLF828 і VLT7 для цього підкручують ручку '
                      'натягу. В іншої марки знайдіть гвинт нахилу в інструкції.',
                      'Екран висить криво? У багатьох кронштейнів є гвинт вирівнювання, але порядок у всіх різний. У VLF828 спершу послаблюють один гвинт, а потім обов’язково затягують: він тримає '
                      'телевізор на важелі. У VML41 перед вирівнюванням телевізор знімають.',
                      'Телевізор зсувається або піднімається на планці? Перевірте засувку. У VML41 вона має бути закрита, щоб телевізор не зійшов із пластини.',
                      'Хитається сама пластина? Просто підтягнути ті самі болти мало: якщо анкер порвав гіпсокартон, він більше не втримає. SANUS попереджає, що сам гіпсокартон не витримає ваги '
                      'телевізора, а стіна має тримати вп’ятеро більше, ніж важать телевізор і кронштейн разом.',
                      'Надішліть фото телевізора повністю і збоку, зі щілиною, якщо вона є, а також діагональ і тип стіни. Ми вдвох знімемо телевізор, подивимося, що за пластиною, і закріпимо його '
                      'заново в стійки або в бетон.'],
            'note': 'Для порівняння: монтаж телевізора до 55 дюймів на ваш кронштейн коштує $[W1] на дерев’яних стійках, бетон, блок або металеві стійки додають $[W1a]. Пошкоджені деталі кронштейна '
                    'більше не використовуйте, запитайте нові у виробника.'}},
    {'slug': 'how-much-weight-drywall-anchors-hold',
     'updated': '2027-01-02',
     'services': ['small-repairs'],
     'sources': [('ITW Buildex, 2026 catalog, page 29', 'https://www.itwbuildex.com/media/sxvpapan/itw-buildex-2026-product-catalog.pdf'),
                 ('Toggler, SNAPTOGGLE data sheet', 'https://toggler.com/wp-content/uploads/2025/10/SNAPTOGGLE%C2%AE-Heavy-Duty-Toggle-Bolts-2024_compressed.pdf')],
     'en': {'title': 'How Much Weight Can Drywall Anchors Hold? By Type',
            'desc': "Makers' numbers for half-inch drywall: plastic 30 lb, metal 40, toggle bolt 238 at breaking point. Plan on a quarter. Two shelves hung: $[W6].",
            'q': 'How much weight can drywall anchors hold?',
            'a': "In half-inch drywall a light plastic anchor broke out at about 30 pounds, a zinc screw-in one at 40 and a SNAPTOGGLE bolt at 238, by the makers' own tests. Those are breaking points, "
                 'not safe loads. Toggler points to a quarter of the test load, so plan on roughly 7, 10 and 59 pounds. For anything heavy, use a stud. Double Duty Crew hangs up to two floating shelves '
                 'for $[W6].',
            'steps': ['Check the thickness of your drywall. ITW Buildex gives its light plastic anchor 25 pounds in 3/8-inch drywall, 30 in half-inch and 40 in 5/8-inch.',
                      'Compare types in half-inch drywall, breaking point by the makers: light plastic 30 pounds, light zinc 40, medium-duty 50, Twist-N-Lock 75, heavy-duty E-Z Toggle 85, SNAPTOGGLE 238 '
                      'with the 3/16-inch bolt and 265 with the 1/4-inch.',
                      'Take a quarter of the number. In the same order that is about 7, 10, 12, 18, 21, 59 and 66 pounds for one anchor pulled straight out of the wall.',
                      'Take off more for depth. Toggler says the hold drops as the load sits farther from the wall, so a deep shelf pulls harder than a flat picture of the same weight.',
                      'Mind old or damp drywall. Both makers warn that age, moisture or the condition of the wall change the result. If the wall is soft or has been wet, do not trust the chart.',
                      'For a TV, look for studs or concrete. ITW Buildex prints a plain warning on these anchors: do not use for mounting televisions.'],
            'note': 'The quarter rule comes from Toggler; applying it to the ITW anchors is our arithmetic. The limit on the package of your own anchor comes first.'},
     'es': {'title': 'Cuánto peso aguantan los anclajes para drywall',
            'desc': 'Datos de fabricantes en drywall de ½ pulgada: plástico 30 libras, metal 40, SNAPTOGGLE 238 al romperse. Cuente con un cuarto. Repisas: $[W6].',
            'q': '¿Cuánto peso aguantan los anclajes para drywall?',
            'a': 'En drywall de media pulgada, según las pruebas de los fabricantes, un anclaje ligero de plástico cedió con unas 30 libras (14 kg), uno de zinc con 40 (18 kg) y un perno SNAPTOGGLE con '
                 '238 (108 kg). Es el punto de rotura, no una carga segura. Toggler recomienda contar con un cuarto: unas 7, 10 y 59 libras. Para algo pesado, busque un montante. Double Duty Crew '
                 'instala hasta dos repisas flotantes por $[W6].',
            'steps': ['Revise el grosor del drywall. ITW Buildex da a su anclaje ligero de plástico 25 libras en drywall de 3/8, 30 en el de media pulgada y 40 en el de 5/8.',
                      'Compare los tipos en drywall de media pulgada, punto de rotura según el fabricante: plástico ligero 30 libras, zinc ligero 40, uso medio 50, Twist-N-Lock 75, E-Z Toggle de uso '
                      'pesado 85, SNAPTOGGLE 238 con perno de 3/16 y 265 con el de 1/4.',
                      'Cuente con un cuarto. En el mismo orden son unas 7, 10, 12, 18, 21, 59 y 66 libras por anclaje, si la carga tira recto hacia afuera.',
                      'Descuente más por la profundidad. Toggler dice que la resistencia baja cuanto más lejos de la pared está la carga: una repisa honda tira más que un cuadro plano del mismo peso.',
                      'Cuidado con el drywall viejo o húmedo. Los dos fabricantes advierten que la edad, la humedad o el estado de la pared cambian el resultado. Si la pared está blanda o estuvo mojada, '
                      'no se fíe de la tabla.',
                      'Para un TV, busque montantes o concreto. ITW Buildex lo advierte claramente en estos anclajes: no usar para montar televisores.'],
            'note': 'La regla del cuarto es de Toggler; aplicarla a los anclajes de ITW es cálculo nuestro. Manda siempre el límite del paquete de su anclaje.'},
     'ru': {'title': 'Сколько выдерживает дюбель в гипсокартоне: по типам',
            'desc': 'Данные производителей для гипсокартона ½ дюйма: пластик 14 кг, цинк 18, SNAPTOGGLE 108 на разрыв. Считайте четверть. Две полки: $[W6].',
            'q': 'Сколько веса выдерживает дюбель в гипсокартоне?',
            'a': 'В гипсокартоне полдюйма, по испытаниям самих производителей, лёгкий пластиковый дюбель вырвало примерно при 30 фунтах (14 кг), цинковый при 40 (18 кг), а болт SNAPTOGGLE при 238 (108 '
                 'кг). Это нагрузка на разрыв, а не рабочая. Toggler советует брать четверть: около 3, 4,5 и 27 кг. Для тяжёлого ищите стойку. Double Duty Crew вешает до двух навесных полок за $[W6].',
            'steps': ['Узнайте толщину гипсокартона. Для лёгкого пластикового дюбеля ITW Buildex даёт 25 фунтов (11 кг) в листе 3/8 дюйма, 30 (14 кг) в листе ½ и 40 (18 кг) в листе 5/8.',
                      'Сравните типы в листе ½ дюйма, нагрузка на разрыв по данным производителей: лёгкий пластик 14 кг, лёгкий цинк 18, средний 23, Twist-N-Lock 34, усиленный E-Z Toggle 39, SNAPTOGGLE '
                      '108 с болтом 3/16 дюйма и 120 с болтом ¼.',
                      'Возьмите четверть. В том же порядке это около 3, 4,5, 5,5, 8, 9,5, 27 и 30 кг на один дюбель, если груз тянет прямо от стены.',
                      'Сделайте поправку на глубину. Toggler пишет, что чем дальше груз от стены, тем слабее держит крепёж: глубокая полка тянет сильнее, чем плоская картина того же веса.',
                      'Осторожнее со старым и сырым гипсокартоном. Оба производителя предупреждают, что возраст, влага или состояние стены меняют результат. Если стена мягкая или намокала, таблице не '
                      'верьте.',
                      'Для телевизора ищите стойки или бетон. ITW Buildex прямо пишет об этих дюбелях: не использовать для монтажа телевизоров.'],
            'note': 'Правило четверти даёт Toggler, к дюбелям ITW его применили мы сами. Главнее всего предел на упаковке вашего дюбеля.'},
     'uk': {'title': 'Скільки тримає дюбель у гіпсокартоні: за типами',
            'desc': 'Дані виробників для гіпсокартону ½ дюйма: пластик 14 кг, цинк 18, SNAPTOGGLE 108 на розрив. Рахуйте чверть. Дві полиці: $[W6].',
            'q': 'Скільки ваги витримує дюбель у гіпсокартоні?',
            'a': 'У гіпсокартоні пів дюйма, за випробуваннями самих виробників, легкий пластиковий дюбель вирвало приблизно за 30 фунтів (14 кг), цинковий за 40 (18 кг), а болт SNAPTOGGLE за 238 (108 '
                 'кг). Це навантаження на розрив, а не робоче. Toggler радить брати чверть: близько 3, 4,5 і 27 кг. Для важкого шукайте стійку. Double Duty Crew вішає до двох навісних полиць за $[W6].',
            'steps': ['Дізнайтеся товщину гіпсокартону. Для легкого пластикового дюбеля ITW Buildex дає 25 фунтів (11 кг) у листі 3/8 дюйма, 30 (14 кг) у листі ½ і 40 (18 кг) у листі 5/8.',
                      'Порівняйте типи в листі ½ дюйма, навантаження на розрив за даними виробників: легкий пластик 14 кг, легкий цинк 18, середній 23, Twist-N-Lock 34, посилений E-Z Toggle 39, '
                      'SNAPTOGGLE 108 з болтом 3/16 дюйма і 120 з болтом ¼.',
                      'Візьміть чверть. У тому самому порядку це близько 3, 4,5, 5,5, 8, 9,5, 27 і 30 кг на один дюбель, якщо вантаж тягне прямо від стіни.',
                      'Зробіть поправку на глибину. Toggler пише, що чим далі вантаж від стіни, то слабше тримає кріплення: глибока полиця тягне сильніше, ніж пласка картина тієї самої ваги.',
                      'Обережніше зі старим і вологим гіпсокартоном. Обидва виробники попереджають, що вік, волога або стан стіни змінюють результат. Якщо стіна м’яка або намокала, таблиці не вірте.',
                      'Для телевізора шукайте стійки або бетон. ITW Buildex прямо пише про ці дюбелі: не використовувати для монтажу телевізорів.'],
            'note': 'Правило чверті дає Toggler, до дюбелів ITW його застосували ми самі. Найголовніша межа на упаковці вашого дюбеля.'}},
    {'slug': 'closet-door-off-track',
     'updated': '2027-01-02',
     'services': ['small-repairs'],
     'sources': [('Johnson Hardware, 2200F sliding doors', 'https://johnsonhardware.com/Content/Images/uploaded/Installation/SD/IN2200FS.pdf'),
                 ('Johnson Hardware, 111SD sliding doors', 'https://johnsonhardware.com/Content/Images/uploaded/Installation/SD/IN111BYP.pdf'),
                 ('Johnson Hardware, 1700 folding doors', 'https://johnsonhardware.com/Content/Images/uploaded/Installation/FD/IN1700FD.pdf')],
     'en': {'title': 'Closet Door Off Track: How to Put It Back',
            'desc': 'Sliding or folding door: how it goes back on the track, why it keeps coming off and which part to check. Send a photo and we tell you the price before we come.',
            'q': 'How do you put a closet door back on its track?',
            'a': 'A sliding door usually hangs from rollers at the top: tilt the bottom toward you, lift it, set the rollers on the rail and let the door swing down into its floor guide. A folding door '
                 'stands on a pin at the bottom and turns on another at the top, and both have to sit in their sockets. Send Double Duty Crew a photo of the door and its track, and we tell you the price before we come.',
            'steps': ['Take the door off fully if it hangs by one roller. A mirrored door is heavy, so have a second person hold it. Some of them roll on wheels at the bottom instead, so look first.',
                      'Look at the rollers and the rail. A cracked wheel, a loose screw or a bent rail will throw the door off again, so fix that first.',
                      'Sliding doors go in one at a time, the rear one first. Johnson Hardware shows it for its 2200F set: tilt the door, rest the hangers on the rear rail, then do the same with the '
                      'front door on the front rail.',
                      'Set the height. On that set the hangers go to the top of their slots for installing, and then you adjust them. The door should clear the floor and close evenly along the frame.',
                      'Check the floor guide. It keeps the doors in line and does not carry them. If it is missing or loose, the bottom swings and the rollers jump. On carpet Johnson adds a riser under '
                      'the guide.',
                      'Folding door: seat the top pin first. On the Johnson 1700 the top pin locks into the track and the bottom one drops into a spring-loaded bracket on the jamb. If the bracket has '
                      'shifted, the door drops out again.'],
            'note': 'Buy parts for your own door. Johnson makes the 2200F set only for 1-3/8-inch doors up to 75 pounds and the 111SD for doors up to 150, so rollers that look alike may not fit. Send a '
                    'photo of the top and bottom corner, and we tell you what to buy.'},
     'es': {'title': 'Puerta de clóset fuera del riel: cómo colocarla',
            'desc': 'Corrediza o plegable: cómo vuelve al riel, por qué se sale otra vez y qué pieza revisar. Envíe una foto y le decimos el precio antes de ir.',
            'q': '¿Cómo se vuelve a poner la puerta del clóset en el riel?',
            'a': 'Una puerta corrediza casi siempre cuelga de unas ruedas arriba: incline la parte de abajo hacia usted, levántela, apoye las ruedas en el riel y déjela bajar hasta la guía del piso. Una '
                 'puerta plegable se apoya en un perno abajo y gira en otro arriba; los dos deben estar en su lugar. Envíe a Double Duty Crew una foto de la puerta y su riel, y le decimos el precio antes de ir.',
            'steps': ['Si la puerta cuelga de una sola rueda, quítela del todo. Una puerta con espejo pesa mucho: que otra persona la sostenga. Algunas ruedan sobre ruedas de abajo; mire antes de '
                      'levantarla.',
                      'Mire las ruedas y el riel. Una rueda rota, un tornillo flojo o un riel doblado la sacarán otra vez; arregle eso primero.',
                      'Las corredizas se ponen de una en una, primero la de atrás. Así lo muestra Johnson Hardware en su juego 2200F: incline la puerta, apoye los colgadores en el riel trasero y repita '
                      'con la de adelante en el riel delantero.',
                      'Ajuste la altura. En ese juego los colgadores se suben al máximo para instalar y después se regulan. La puerta no debe rozar el piso y debe cerrar pareja contra el marco.',
                      'Revise la guía del piso. Mantiene las puertas alineadas, no carga su peso. Si falta o está floja, la parte de abajo se mueve y las ruedas saltan. Sobre alfombra, Johnson agrega un '
                      'suplemento debajo de la guía.',
                      'Puerta plegable: coloque primero el perno de arriba. En la Johnson 1700 se traba en el riel, y el de abajo entra en un soporte con resorte fijado al marco. Si ese soporte se '
                      'corrió, la puerta se sale otra vez.'],
            'note': 'Compre piezas para su puerta. Johnson hace el juego 2200F solo para puertas de 1-3/8 de pulgada y hasta 75 libras (34 kg), y el 111SD para puertas de hasta 150 (68 kg): unas ruedas '
                    'parecidas pueden no servir. Envíe una foto de la esquina de arriba y la de abajo y le decimos qué comprar.'},
     'ru': {'title': 'Дверь шкафа сошла с рельса: как поставить обратно',
            'desc': 'Раздвижная или складная дверь: как вернуть её на рельс, почему слетает снова и что проверить. Пришлите фото, и мы назовём цену до приезда.',
            'q': 'Как поставить дверь шкафа обратно на рельс?',
            'a': 'Раздвижная дверь обычно висит на верхних роликах: наклоните низ к себе, приподнимите дверь, поставьте ролики на рельс и опустите её в напольную направляющую. Складная дверь стоит на '
                 'нижнем штыре и поворачивается на верхнем, оба должны сидеть в гнёздах. Пришлите Double Duty Crew фото двери и направляющей, и мы назовём цену до приезда.',
            'steps': ['Если дверь висит на одном ролике, снимите её полностью. Зеркальная дверь тяжёлая, пусть её придержит второй человек. Некоторые такие двери едут на нижних колёсах, посмотрите '
                      'заранее.',
                      'Осмотрите ролики и рельс. Из-за треснувшего колеса, ослабшего винта или погнутого рельса дверь слетит снова, сначала исправьте это.',
                      'Раздвижные двери ставят по одной, первой заднюю. Так показывает Johnson Hardware для комплекта 2200F: наклоните дверь, поставьте подвесы на задний рельс, потом так же переднюю на '
                      'передний.',
                      'Отрегулируйте высоту. В этом комплекте на время установки подвесы поднимают до верха прорезей, а потом подстраивают. Дверь не должна задевать пол и должна ровно прилегать к раме.',
                      'Проверьте направляющую на полу. Она держит двери в линию, а не несёт их вес. Если её нет или она шатается, низ гуляет и ролики соскакивают. На ковре Johnson ставит под неё '
                      'подкладку.',
                      'Складная дверь: сначала вставьте верхний штырь. У Johnson 1700 он защёлкивается в рельсе, а нижний входит в подпружиненный кронштейн на косяке. Если кронштейн сместился, дверь '
                      'выпадет опять.'],
            'note': 'Детали покупайте под свою дверь. Комплект 2200F Johnson делает только для дверей толщиной 1-3/8 дюйма (35 мм) и весом до 75 фунтов (34 кг), а 111SD для дверей до 150 (68 кг), '
                    'поэтому похожие ролики могут не подойти. Пришлите фото верхнего и нижнего угла, скажем, что купить.'},
     'uk': {'title': 'Двері шафи зійшли з рейки: як поставити назад',
            'desc': 'Розсувні чи складні двері: як повернути на рейку, чому злітають знову і що перевірити. Надішліть фото, і ми назвемо ціну до приїзду.',
            'q': 'Як поставити двері шафи назад на рейку?',
            'a': 'Розсувні двері зазвичай висять на верхніх роликах: нахиліть низ до себе, підніміть двері, поставте ролики на рейку й опустіть їх у напрямну на підлозі. Складні двері стоять на нижньому '
                 'штирі й повертаються на верхньому, обидва мають сидіти в гніздах. Надішліть Double Duty Crew фото дверей і напрямної, і ми назвемо ціну до приїзду.',
            'steps': ['Якщо двері висять на одному ролику, зніміть їх повністю. Дзеркальні двері важкі, нехай їх притримає друга людина. Деякі такі двері їдуть на нижніх колесах, подивіться заздалегідь.',
                      'Огляньте ролики й рейку. Через тріснуте колесо, ослаблений гвинт або погнуту рейку двері злетять знову, спершу виправте це.',
                      'Розсувні двері ставлять по одних, першими задні. Так показує Johnson Hardware для комплекту 2200F: нахиліть двері, поставте підвіси на задню рейку, потім так само передні на '
                      'передню.',
                      'Відрегулюйте висоту. У цьому комплекті на час встановлення підвіси піднімають до верху прорізів, а потім підлаштовують. Двері не мають зачіпати підлогу й мають рівно прилягати до '
                      'рами.',
                      'Перевірте напрямну на підлозі. Вона тримає двері в лінію, а не несе їхню вагу. Якщо її немає або вона хитається, низ гуляє й ролики зіскакують. На килимі Johnson ставить під неї '
                      'підкладку.',
                      'Складні двері: спершу вставте верхній штир. У Johnson 1700 він заклацується в рейці, а нижній входить у підпружинений кронштейн на одвірку. Якщо кронштейн змістився, двері '
                      'випадуть знову.'],
            'note': 'Деталі купуйте під свої двері. Комплект 2200F Johnson робить лише для дверей завтовшки 1-3/8 дюйма (35 мм) і вагою до 75 фунтів (34 кг), а 111SD для дверей до 150 (68 кг), тож схожі '
                    'ролики можуть не підійти. Надішліть фото верхнього й нижнього кута, скажемо, що купити.'}},
]
