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
]
