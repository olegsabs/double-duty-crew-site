(() => {
'use strict';
// Visible copy stays in HTML. Prices in controls come from numeric attributes.
const $ = (selector, root=document) => root.querySelector(selector);
const all = (selector, root=document) => [...root.querySelectorAll(selector)];
const form = $('#qform');
const motionOff = matchMedia('(prefers-reduced-motion: reduce)');
// A link that arrives with #section: pictures and the film give the page its full length after the browser has
// already jumped, so the jump lands short. Go there again once the page has settled, unless the visitor has moved.
if (location.hash.length > 1) {
  let moved = false;
  const stopIt = () => { moved = true; };
  for (const ev of ['wheel', 'touchstart', 'keydown', 'pointerdown']) addEventListener(ev, stopIt, { once: true, passive: true });
  const again = () => {
    if (moved) return;
    let target = null;
    try { target = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch { /* not an id */ }
    if (target && Math.abs(target.getBoundingClientRect().top) > 80) target.scrollIntoView();
  };
  addEventListener('load', () => { again(); setTimeout(again, 700); setTimeout(again, 1800); });
}
const english = new Map();
for (const node of all('[data-i18n]')) english.set(node.dataset.i18n, node.textContent);
const locales = {
  "skip": [
    "К содержанию",
    "До вмісту",
    "Ir al contenido"
  ],
  "top.reviews": [
    "★ Отзывы клиентов",
    "★ Відгуки клієнтів",
    "★ Opiniones de clientes"
  ],
  "top.post": [
    "Оставить отзыв →",
    "Залишити відгук →",
    "Dejar una reseña →"
  ],
  "nav.services": [
    "Услуги",
    "Послуги",
    "Servicios"
  ],
  "nav.kits": [
    "Цены",
    "Ціни",
    "Precios"
  ],
  "nav.how": [
    "Как работаем",
    "Як працюємо",
    "Cómo trabajamos"
  ],
  "nav.areas": [
    "Где работаем",
    "Де працюємо",
    "Cobertura"
  ],
  "nav.lang": [
    "Язык",
    "Мова",
    "Idioma"
  ],
  "hero.location": [
    "Услуги для квартир · Юго-восток Флориды",
    "Послуги для квартир · Південний схід Флориди",
    "Apartamentos · Sureste de Florida"
  ],
  "hero.title": [
    "Фиксируем цену",
    "Узгоджуємо ціну",
    "Precio fijo"
  ],
  "hero.end": [
    "до приезда.",
    "до приїзду.",
    "antes de llegar."
  ],
  "hero.body": [
    "Приедем вдвоём, повесим телевизор, соберём мебель и всё за собой уберём.",
    "Приїдемо вдвох, повісимо телевізор, зберемо меблі та приберемо за собою.",
    "Vamos dos, montamos tu TV, armamos los muebles y dejamos tu apartamento impecable."
  ],
  "hero.price": [
    "Узнать цену",
    "Дізнатися ціну",
    "Ver mi precio"
  ],
  "hero.text": [
    "Фото по SMS",
    "Фото в SMS",
    "Enviar foto"
  ],
  "min": [
    "Минимум за выезд $[MIN], с мебелью $[MINF]",
    "Мінімум за виїзд $[MIN], з меблями $[MINF]",
    "Mínimo por visita $[MIN], con muebles $[MINF]"
  ],
  "hero.tv": [
    "ТВ на стене",
    "ТВ на стіні",
    "TV en la pared"
  ],
  "hero.furniture": [
    "Сборка мебели",
    "Збирання меблів",
    "Armado de muebles"
  ],
  "fromLow": [
    "от $[A3n]",
    "від $[A3n]",
    "desde $[A3n]"
  ],
  "hero.alt": [
    "Квартира у океана с телевизором на стене и тумбой из ореха.",
    "Квартира біля океану з телевізором на стіні й горіховою тумбою.",
    "Apartamento frente al mar con TV en la pared y un mueble de nogal."
  ],
  "hero.replay": [
    "Повторить",
    "Повторити",
    "Repetir"
  ],
  "hero.before": [
    "До",
    "До",
    "Antes"
  ],
  "hero.after": [
    "После",
    "Після",
    "Después"
  ],
  "reviews.title": [
    "Отзывы клиентов",
    "Відгуки клієнтів",
    "Opiniones de clientes"
  ],
  "reviews.more": [
    "Ещё 4 отзыва",
    "Ще 4 відгуки",
    "4 opiniones más"
  ],
  "reviews.fitness": [
    "Сборка тренажёров",
    "Складання тренажерів",
    "Armado de equipos de gimnasio"
  ],
  "services.title": [
    "Всё для квартиры",
    "Усе для квартири",
    "Todo para tu apartamento"
  ],
  "services.furniture": [
    "Сборка мебели",
    "Збирання меблів",
    "Armado de muebles"
  ],
  "services.furnitureInfo": [
    "Собираем мебель из IKEA, Crate & Barrel, West Elm, Wayfair и Amazon.",
    "Збираємо меблі з IKEA, Crate & Barrel, West Elm, Wayfair та Amazon.",
    "Armamos muebles de IKEA, Crate & Barrel, West Elm, Wayfair y Amazon."
  ],
  "services.tv": [
    "Монтаж ТВ",
    "Монтаж ТВ",
    "Montaje de TV"
  ],
  "services.tvInfo": [
    "До 55″ на ваш кронштейн, на деревянный каркас. Спрячем провода за $[W1d], короб покупаете вы.",
    "До 55″ на ваш кронштейн, на дерев’яний каркас. Сховаємо дроти за $[W1d], короб купуєте ви.",
    "Hasta 55″ con tu soporte sobre montantes de madera. Ocultamos los cables por $[W1d]; usted compra la canaleta."
  ],
  "services.lift": [
    "Перенос тяжестей",
    "Перенесення важких речей",
    "Carga de objetos pesados"
  ],
  "services.liftInfo": [
    "Два человека на срок до двух часов. Переставим мебель и перенесём тяжёлое внутри дома. Траки не грузим.",
    "Двоє людей на термін до двох годин. Переставимо меблі й перенесемо важке всередині дому. Траки не вантажимо.",
    "Dos personas por un máximo de dos horas. Reordenamos los muebles y llevamos lo pesado dentro de tu casa. No cargamos camiones."
  ],
  "services.fix": [
    "Мелкий ремонт",
    "Дрібний ремонт",
    "Reparaciones menores"
  ],
  "services.fixInfo": [
    "Заедает дверь, разболталась петля или шатается полка? Первая мелкая работа стоит $[R1], каждая следующая $[R1x].",
    "Заїдають двері, розхиталася петля чи полиця? Перша дрібна робота коштує $[R1], кожна наступна $[R1x].",
    "Una puerta atascada, una bisagra floja o un estante inestable. El primer arreglo cuesta $[R1] y cada uno adicional $[R1x]."
  ],
  "services.home": [
    "Подготовка к приезду и отъезду",
    "Підготовка до приїзду й від’їзду",
    "Tu hogar listo al llegar y al partir"
  ],
  "services.homeInfo": [
    "Подготовим квартиру к сезону или закроем её после вашего отъезда. Пришлём фотоотчёт.",
    "Підготуємо квартиру до сезону або закриємо після вашого від’їзду. Надішлемо фотозвіт.",
    "Preparamos tu apartamento para la temporada o lo cerramos al irte. Recibirás un informe con fotos."
  ],
  "services.fromH3": [
    "от $[H3]",
    "від $[H3]",
    "desde $[H3]"
  ],
  "services.pick": [
    "В план",
    "До плану",
    "Añadir al plan"
  ],
  "kits.media": [
    "ТВ-зона",
    "ТВ-зона",
    "Zona de TV"
  ],
  "kits.bed": [
    "Спальня",
    "Спальня",
    "Dormitorio"
  ],
  "brands.kicker": [
    "Любая коробка, любой магазин",
    "Будь-яка коробка, будь-який магазин",
    "Cualquier caja, cualquier tienda"
  ],
  "brands.title": [
    "От IKEA до Crate & Barrel",
    "Від IKEA до Crate & Barrel",
    "De IKEA a Crate & Barrel"
  ],
  "brands.lead": [
    "Собираем то, что вы заказали: плоская коробка или дизайнерская вещь, с инструкцией или без. Цена зависит от предмета, а не от марки.",
    "Збираємо те, що ви замовили: пласка коробка чи дизайнерська річ, з інструкцією або без. Ціна залежить від предмета, а не від марки.",
    "Armamos lo que usted pidió: caja plana o pieza de diseño, con manual o sin él. El precio depende del mueble, no de la marca."
  ],
  "brands.g1": [
    "Дизайнерские магазины",
    "Дизайнерські магазини",
    "Tiendas de diseño"
  ],
  "brands.g2": [
    "На каждый день",
    "На щодень",
    "Para todos los días"
  ],
  "brands.g3": [
    "Гардеробные и полки",
    "Гардеробні та полиці",
    "Clósets y repisas"
  ],
  "brands.note": [
    "Double Duty Crew работает независимо. Мы не связаны с этими марками, не уполномочены и не рекомендованы ими. Все названия принадлежат их владельцам.",
    "Double Duty Crew працює незалежно. Ми не пов’язані з цими марками, не уповноважені й не рекомендовані ними. Усі назви належать їхнім власникам.",
    "Double Duty Crew es un servicio independiente. No estamos afiliados a estas marcas ni autorizados o avalados por ellas. Todos los nombres pertenecen a sus dueños."
  ],
  "setup.kicker": [
    "Только переехали",
    "Щойно переїхали",
    "Recién mudados"
  ],
  "setup.title": [
    "Setup Day: дом готов к вечеру",
    "Setup Day: дім готовий до вечора",
    "Setup Day: su casa lista esta noche"
  ],
  "setup.lead": [
    "Пришлите список. Ответим фиксированной ценой именно за него и самым коротким визитом, в который он помещается. Цену вы знаете до начала, а в конце получаете фото каждой вещи.",
    "Надішліть список. Відповімо фіксованою ціною саме за нього і найкоротшим візитом, у який він уміщується. Ціну ви знаєте до початку, а наприкінці отримуєте фото кожної речі.",
    "Envíenos su lista. Le mandamos un precio fijo por exactamente eso y la visita más corta en la que cabe. Usted sabe el precio antes de empezar y recibe fotos de cada pieza al terminar."
  ],
  "setup.inc1": [
    "Собираем мебель и крепим её к стене",
    "Збираємо меблі та кріпимо їх до стіни",
    "Armamos los muebles y los anclamos a la pared"
  ],
  "setup.inc2": [
    "Вешаем телевизоры, картины, зеркала, полки, карнизы и жалюзи",
    "Вішаємо телевізори, картини, дзеркала, полиці, карнизи та жалюзі",
    "Colgamos televisores, cuadros, espejos, repisas, barras de cortina y persianas"
  ],
  "setup.inc3": [
    "Расставляем всё так, как вам нужно",
    "Розставляємо все так, як вам потрібно",
    "Colocamos todo donde usted lo quiere"
  ],
  "setup.inc4": [
    "Защищаем пол и стены, пока работаем",
    "Захищаємо підлогу і стіни, поки працюємо",
    "Protegemos pisos y paredes mientras trabajamos"
  ],
  "setup.inc5": [
    "Выносим упаковку и пылесосим перед уходом",
    "Виносимо упаковку і пилососимо перед виходом",
    "Sacamos los empaques y aspiramos antes de irnos"
  ],
  "setup.not": [
    "Не входит: электрика, сантехника, проводка в стене, кронштейны и другие материалы, перевозка между адресами.",
    "Не входить: електрика, сантехніка, проводка в стіні, кронштейни та інші матеріали, перевезення між адресами.",
    "No incluye: electricidad, plomería, cableado dentro de la pared, soportes y otros materiales, transporte entre direcciones."
  ],
  "setup.task": [
    "Одна работа",
    "Одна робота",
    "Una tarea"
  ],
  "setup.two": [
    "2 часа, один мастер",
    "2 години, один майстер",
    "2 horas, uno de nosotros"
  ],
  "setup.one": [
    "До 4 часов, один мастер",
    "До 4 годин, один майстер",
    "Hasta 4 horas, uno de nosotros"
  ],
  "setup.half": [
    "Полдня вдвоём, до 4 часов",
    "Пів дня вдвох, до 4 годин",
    "Medio día, los dos, hasta 4 horas"
  ],
  "setup.halfEach": [
    "по $[B4h/2] за каждого",
    "по $[B4h/2] за кожного",
    "$[B4h/2] por cada uno"
  ],
  "setup.day": [
    "Целый день вдвоём, до 8 часов",
    "Цілий день удвох, до 8 годин",
    "Día completo, los dos, hasta 8 horas"
  ],
  "setup.dayEach": [
    "по $[B4/2] за каждого",
    "по $[B4/2] за кожного",
    "$[B4/2] por cada uno"
  ],
  "setup.from": [
    "от",
    "від",
    "desde"
  ],
  "setup.cta": [
    "Прислать фото комнат",
    "Надіслати фото кімнат",
    "Enviar fotos de los cuartos"
  ],
  "setup.cta2": [
    "Узнать цену",
    "Дізнатися ціну",
    "Ver mi precio"
  ],
  "setup.note": [
    "Выбирать не нужно. Мы посоветуем самый короткий визит, в который помещается ваш список. Короткий понятный список считаем по ценам за каждую работу, если так дешевле.",
    "Обирати не потрібно. Ми порадимо найкоротший візит, у який уміщується ваш список. Короткий зрозумілий список рахуємо за цінами за кожну роботу, якщо так дешевше.",
    "No tiene que elegir. Le recomendamos la visita más corta en la que cabe su lista. Una lista corta y clara se cobra por tarea cuando sale más barato."
  ],
  "setup.more": [
    "Как проходит этот день",
    "Як проходить цей день",
    "Cómo es ese día"
  ],
  "kits.total": [
    "Итого за выезд",
    "Разом за виїзд",
    "Total de la visita"
  ],
  "kits.volume": [
    "Сборка {sum}, скидка за объём {pct}%: −{off}",
    "Збирання {sum}, знижка за обсяг {pct}%: −{off}",
    "Armado {sum}, descuento por volumen {pct}%: −{off}"
  ],
  "kits.minimum": [
    "С учётом минимума",
    "З урахуванням мінімуму",
    "Mínimo aplicado"
  ],
  "task.cover": [
    "Спрятать провода, короб покупаете вы",
    "Сховати дроти, короб купуєте ви",
    "Ocultar cables, usted compra la canaleta"
  ],
  "task.sound": [
    "Монтаж саундбара",
    "Монтаж саундбара",
    "Montaje de barra de sonido"
  ],
  "task.shelf": [
    "Книжный шкаф или открытый стеллаж",
    "Книжкова шафа або відкритий стелаж",
    "Librero o estantería abierta"
  ],
  "task.hooks": [
    "Планка с крючками или вешалка на стену",
    "Планка з гачками або вішак на стіну",
    "Perchero de pared"
  ],
  "task.track": [
    "Карниз-трек на потолок из гипсокартона, до 3 м",
    "Карниз-трек на стелю з гіпсокартону, до 3 м",
    "Riel de cortina en techo de drywall, hasta 3 m"
  ],
  "task.photos": [
    "Ваши картины или фотоплитки, до 5 на одной стене",
    "Ваші картини або фотоплитки, до 5 на одній стіні",
    "Sus cuadros o fotos adhesivas, hasta 5 en una pared"
  ],
  "chip.photos": [
    "Картины и фотоплитки",
    "Картини та фотоплитки",
    "Cuadros y fotos adhesivas"
  ],
  "task.floats": [
    "Навесные полки, до 2 шт.",
    "Навісні полиці, до 2 шт.",
    "Repisas flotantes, hasta 2"
  ],
  "task.lights": [
    "Ваши гирлянды на патио, до 15 м, розетка рядом",
    "Ваші гірлянди на патіо, до 15 м, розетка поруч",
    "Tus luces de patio, hasta 15 m, con enchufe cerca"
  ],
  "from.A1": [
    "от $[A1]",
    "від $[A1]",
    "desde $[A1]"
  ],
  "from.A5c": [
    "от $[A5c]",
    "від $[A5c]",
    "desde $[A5c]"
  ],
  "from.A3n": [
    "от $[A3n]",
    "від $[A3n]",
    "desde $[A3n]"
  ],
  "from.A3": [
    "от $[A3]",
    "від $[A3]",
    "desde $[A3]"
  ],
  "from.A5": [
    "от $[A5]",
    "від $[A5]",
    "desde $[A5]"
  ],
  "from.A5b": [
    "от $[A5b]",
    "від $[A5b]",
    "desde $[A5b]"
  ],
  "from.A5v": [
    "от $[A5v]",
    "від $[A5v]",
    "desde $[A5v]"
  ],
  "from.A6": [
    "от $[A6]",
    "від $[A6]",
    "desde $[A6]"
  ],
  "plan.from": [
    "от",
    "від",
    "desde"
  ],
  "task.twin": [
    "Детская или подростковая кровать",
    "Дитяче або підліткове ліжко",
    "Cama infantil o juvenil"
  ],
  "task.desk": [
    "Письменный или обычный стол",
    "Письмовий або звичайний стіл",
    "Escritorio o mesa"
  ],
  "kind.twin0": [
    "Обычная",
    "Звичайне",
    "Normal"
  ],
  "kind.twin1": [
    "С ящиками, двухъярусная",
    "З шухлядами, двоярусне",
    "Con cajones o litera"
  ],
  "style.bed": [
    "Для двоих",
    "Для двох",
    "Para dos"
  ],
  "style.beauty": [
    "Туалетный столик",
    "Туалетний столик",
    "Con tocador"
  ],
  "style.teen": [
    "Подросток",
    "Підліток",
    "Juvenil"
  ],
  "tag.art": [
    "Картина",
    "Картина",
    "Cuadro"
  ],
  "tag.curtain": [
    "Шторы",
    "Штори",
    "Cortinas"
  ],
  "tag.mirror": [
    "Зеркало",
    "Дзеркало",
    "Espejo"
  ],
  "tag.chair": [
    "Кресло",
    "Крісло",
    "Sillón"
  ],
  "tag.vanity": [
    "Туалетный столик",
    "Туалетний столик",
    "Tocador"
  ],
  "tag.desk": [
    "Стол",
    "Стіл",
    "Escritorio"
  ],
  "tag.shelf": [
    "Стеллаж",
    "Стелаж",
    "Estantería"
  ],
  "task.chair": [
    "Кресло",
    "Крісло",
    "Sillón"
  ],
  "task.side": [
    "Маленький приставной столик",
    "Маленький приставний столик",
    "Mesita auxiliar"
  ],
  "tag.table": [
    "Столик",
    "Столик",
    "Mesita"
  ],
  "tag.floats": [
    "Полки",
    "Полиці",
    "Repisas"
  ],
  "tag.hooks": [
    "Крючки",
    "Гачки",
    "Ganchos"
  ],
  "kind.tv0": [
    "До 55″",
    "До 55″",
    "Hasta 55″"
  ],
  "kind.tv1": [
    "56–65″",
    "56–65″",
    "56 a 65″"
  ],
  "kind.tv2": [
    "66–85″",
    "66–85″",
    "66 a 85″"
  ],
  "kind.bed0": [
    "До Queen",
    "До Queen",
    "Hasta queen"
  ],
  "kind.bed1": [
    "King",
    "King",
    "King"
  ],
  "kind.bed2": [
    "С ящиками, двухъярусная",
    "З ящиками, двоярусна",
    "Con cajones o litera"
  ],
  "kind.dresser0": [
    "До 4 ящиков",
    "До 4 шухляд",
    "Hasta 4 cajones"
  ],
  "kind.dresser1": [
    "5–6",
    "5–6",
    "5 o 6"
  ],
  "kind.dresser2": [
    "7 и больше",
    "7 і більше",
    "7 o más"
  ],
  "make.line": [
    "Бренд",
    "Бренд",
    "Marca"
  ],
  "make.ask": [
    "Бренд или модель мебели, если знаете",
    "Бренд або модель меблів, якщо знаєте",
    "Marca o modelo del mueble, si lo sabes"
  ],
  "make.note": [
    "Точную цену назовём до выезда по фото этикетки с коробки.",
    "Точну ціну назвемо до виїзду за фото етикетки з коробки.",
    "Damos el precio final antes de ir, con una foto de la etiqueta de la caja."
  ],
  "task.vanity": [
    "Туалетный столик, зеркало с подсветкой",
    "Туалетний столик, дзеркало з підсвіткою",
    "Tocador con espejo iluminado"
  ],
  "task.art": [
    "Картина, 60–120 см",
    "Картина, 60–120 см",
    "Cuadro, de 24 a 48 pulgadas"
  ],
  "task.mirror": [
    "Зеркало на стену, 60–120 см",
    "Дзеркало на стіну, 60–120 см",
    "Espejo de pared, de 24 a 48 pulgadas"
  ],
  "task.curtain": [
    "Карниз и шторы, одно окно",
    "Карниз і штори, одне вікно",
    "Barra y cortinas, una ventana"
  ],
  "task.console": [
    "Сборка тумбы под ТВ",
    "Збирання тумби під ТВ",
    "Armado de mueble de TV"
  ],
  "task.bed": [
    "Кровать",
    "Ліжко",
    "Cama"
  ],
  "task.night": [
    "Тумбочка",
    "Тумбочка",
    "Mesa de noche"
  ],
  "task.dresser": [
    "Комод",
    "Комод",
    "Cómoda"
  ],
  "task.crib": [
    "Детская кроватка",
    "Дитяче ліжечко",
    "Cuna"
  ],
  "task.anchor": [
    "Крепление от опрокидывания",
    "Кріплення від перекидання",
    "Anclaje antivuelco"
  ],
  "plan.go": [
    "Дальше",
    "Далі",
    "Continuar"
  ],
  "room.nursery": [
    "Детская",
    "Дитяча",
    "Cuarto del bebé"
  ],
  "film.watch": [
    "Смотреть, как собирается",
    "Дивитися, як збирається",
    "Ver cómo se arma"
  ],
  "film.close": [
    "Закрыть",
    "Закрити",
    "Cerrar"
  ],
  "film.build": [
    "Собрать эту комнату",
    "Зібрати цю кімнату",
    "Armar esta habitación"
  ],
  "room.note": [
    "Комнаты для примера, это не фото наших работ.",
    "Кімнати для прикладу, це не фото наших робіт.",
    "Habitaciones de ejemplo, no son fotos de nuestros trabajos."
  ],
  "room.also": [
    "В тот же выезд",
    "У той самий виїзд",
    "En la misma visita"
  ],
  "room.all": [
    "Показать все цены",
    "Показати всі ціни",
    "Ver todos los precios"
  ],
  "tag.tv": [
    "Телевизор",
    "Телевізор",
    "TV"
  ],
  "tag.sound": [
    "Саундбар",
    "Саундбар",
    "Barra de sonido"
  ],
  "tag.cover": [
    "Спрятать провода",
    "Сховати дроти",
    "Tapar cables"
  ],
  "tag.console": [
    "Тумба под ТВ",
    "Тумба під ТВ",
    "Mueble de TV"
  ],
  "tag.crib": [
    "Кроватка",
    "Ліжечко",
    "Cuna"
  ],
  "tag.dresser": [
    "Комод",
    "Комод",
    "Cómoda"
  ],
  "tag.anchor": [
    "Крепление к стене",
    "Кріплення до стіни",
    "Fijación a la pared"
  ],
  "plan.title": [
    "Один выезд, одна цена",
    "Один виїзд, одна ціна",
    "Una visita, un precio"
  ],
  "plan.help": [
    "Выберите комнату и коснитесь того, что нужно. Цена сложится сама.",
    "Виберіть кімнату й торкніться того, що потрібно. Ціна складеться сама.",
    "Elige una habitación y toca lo que necesitas. El precio se suma solo."
  ],
  "plan.other": [
    "Другая задача",
    "Інше завдання",
    "Otra tarea"
  ],
  "plan.check": [
    "Нужно уточнить",
    "Потрібно уточнити",
    "Por confirmar"
  ],
  "plan.empty": [
    "Выберите работу",
    "Виберіть роботу",
    "Elige una tarea"
  ],
  "plan.otherHelp": [
    "Опишите задачу ниже, и мы назовём цену.",
    "Опишіть завдання нижче, і ми назвемо ціну.",
    "Describe la tarea abajo y te daremos un precio."
  ],
  "plan.summary": [
    "Ваш визит",
    "Ваш візит",
    "Tu visita"
  ],
  "plan.tvBase": [
    "ТВ на ваш кронштейн",
    "ТВ на ваш кронштейн",
    "TV con tu soporte"
  ],
  "plan.second": [
    "Второй такой же ТВ · скидка $[W1g]",
    "Другий такий самий ТВ · знижка $[W1g]",
    "Segundo TV igual · $[W1g] menos"
  ],
  "plan.first": [
    "Первая мелкая работа",
    "Перша дрібна робота",
    "Primer arreglo"
  ],
  "plan.extra": [
    "Дополнительные работы",
    "Додаткові роботи",
    "Arreglos adicionales"
  ],
  "plan.lift": [
    "Вдвоём, до 2 часов",
    "Удвох, до 2 годин",
    "Dos personas, hasta 2 horas"
  ],
  "plan.home": [
    "Подготовка к сезону или отъезду, от $[H3]",
    "Підготовка до сезону або від’їзду, від $[H3]",
    "Apertura o cierre de temporada, desde $[H3]"
  ],
  "plan.less": [
    "Убрать одну",
    "Зменшити на один",
    "Quitar uno"
  ],
  "plan.more": [
    "Добавить одну",
    "Додати один",
    "Añadir uno"
  ],
  "plan.clear": [
    "Очистить план",
    "Очистити план",
    "Borrar plan"
  ],
  "plan.wall": [
    "Тип стены",
    "Тип стіни",
    "Tipo de pared"
  ],
  "plan.note": [
    "Коснитесь предмета в комнате. Полную стоимость подтвердим до выезда.",
    "Торкніться предмета в кімнаті. Повну вартість підтвердимо до виїзду.",
    "Toca un objeto de la habitación. Confirmamos el precio total antes de ir."
  ],
  "plan.checkNote": [
    "Проверим список и назовём итоговую цену.",
    "Перевіримо список і назвемо остаточну ціну.",
    "Revisaremos tu lista y te daremos un precio fijo."
  ],
  "plan.limit": [
    "Сократите комментарий, чтобы весь план вошёл в заявку.",
    "Скоротіть коментар, щоб увесь план увійшов у заявку.",
    "Acorta tus comentarios para que quepa el plan completo."
  ],
  "quote.title": [
    "Куда прислать цену",
    "Куди надіслати ціну",
    "A dónde enviar el precio"
  ],
  "quote.multi": [
    "Несколько услуг",
    "Кілька послуг",
    "Varios servicios"
  ],
  "quote.help": [
    "Оставьте номер. Ответим в течение часа, с 8:00 до 20:00, остальное спросим сами.",
    "Залиште номер. Відповімо протягом години, з 8:00 до 20:00, решту запитаємо самі.",
    "Deje su número. Respondemos en menos de una hora, de 8 am a 8 pm, y lo demás lo preguntamos nosotros."
  ],
  "quote.note": [
    "Согласуем цену заранее. Номер нужен только для этой заявки.",
    "Узгодимо ціну заздалегідь. Номер потрібен лише для цієї заявки.",
    "Acordamos el precio antes de empezar. Usamos tu número solo para esta solicitud."
  ],
  "quote.request": [
    "Текст заявки",
    "Текст заявки",
    "Detalles de la solicitud"
  ],
  "hi": [
    "Здравствуйте, Double Duty Crew!",
    "Добрий день, Double Duty Crew!",
    "¡Hola, Double Duty Crew!"
  ],
  "sentH": [
    "Сообщение готово",
    "Повідомлення готове",
    "Su mensaje está listo"
  ],
  "sentP": [
    "Отправьте его, как вам удобно. С 8:00 до 20:00 отвечаем в течение часа, позже — утром.",
    "Надішліть його, як вам зручно. З 8:00 до 20:00 відповідаємо протягом години, пізніше — вранці.",
    "Envíelo como prefiera. Respondemos en menos de una hora entre 8 am y 8 pm, y a primera hora de la mañana fuera de ese horario."
  ],
  "sentEmail": [
    "Открыть письмо",
    "Відкрити лист",
    "Abrir correo"
  ],
  "sentCopy": [
    "Скопировать текст",
    "Скопіювати текст",
    "Copiar texto"
  ],
  "sentCopied": [
    "Скопировано",
    "Скопійовано",
    "Copiado"
  ],
  "sentOr": [
    "Или отправьте SMS на",
    "Або надішліть SMS на",
    "O envíe un mensaje al"
  ],
  "optin": [
    "Я согласен(на) получать SMS и звонки от Double Duty Crew по этой заявке.",
    "Я погоджуюся отримувати SMS і дзвінки від Double Duty Crew щодо цієї заявки.",
    "Acepto recibir mensajes de texto y llamadas de Double Duty Crew sobre esta solicitud."
  ],
  "sending": [
    "Отправляем…",
    "Надсилаємо…",
    "Enviando…"
  ],
  "phoneErr": [
    "Введите мобильный номер США из 10 цифр.",
    "Введіть мобільний номер США з 10 цифр.",
    "Ingrese un número de celular de EE. UU. de 10 dígitos."
  ],
  "okH": [
    "Заявка у нас.",
    "Заявка у нас.",
    "Recibido. Su solicitud ya está con nosotros."
  ],
  "okPhoto": [
    "С фото назовём цену быстрее: отправьте его на",
    "З фото назвемо ціну швидше: надішліть його на",
    "Con una foto le damos el precio más rápido: envíela al"
  ],
  "okP": [
    "С 8:00 до 20:00 ответим в течение часа, позже — утром.",
    "З 8:00 до 20:00 відповімо протягом години, пізніше — вранці.",
    "Respondemos en menos de una hora entre 8 am y 8 pm, y a primera hora de la mañana fuera de ese horario."
  ],
  "form.service": [
    "Услуга",
    "Послуга",
    "Servicio"
  ],
  "form.city": [
    "Город",
    "Місто",
    "Ciudad"
  ],
  "form.details": [
    "Что сделать",
    "Що зробити",
    "Qué hay que hacer"
  ],
  "form.name": [
    "Имя",
    "Ім'я",
    "Su nombre"
  ],
  "form.optin": [
    "Я согласен(на) получать SMS и звонки (в том числе от ИИ-ассистента) от Double Duty Crew по моей заявке. Частота сообщений бывает разной, может взиматься плата за сообщения и передачу данных. Ответьте STOP, чтобы отказаться, HELP, чтобы получить помощь.",
    "Я погоджуюся отримувати SMS і дзвінки (зокрема від ШІ-асистента) від Double Duty Crew щодо моєї заявки. Частота повідомлень буває різною, може стягуватися плата за повідомлення та передачу даних. Надішліть STOP, щоб відмовитися, HELP, щоб отримати допомогу.",
    "Acepto recibir mensajes de texto y llamadas (incluso de un asistente de IA) de Double Duty Crew sobre mi solicitud. La frecuencia de los mensajes varía; pueden aplicarse tarifas de mensajes y datos. Responda STOP para darse de baja, HELP para obtener ayuda."
  ],
  "form.submit": [
    "Отправить заявку",
    "Надіслати заявку",
    "Enviar solicitud"
  ],
  "form.privacy": [
    "Политика конфиденциальности",
    "Політика конфіденційності",
    "Política de privacidad"
  ],
  "form.terms": [
    "Условия SMS",
    "Умови SMS",
    "Términos de SMS"
  ],
  "how.kicker": [
    "В вашей квартире",
    "У вашій квартирі",
    "En tu hogar"
  ],
  "how.title": [
    "Как мы работаем",
    "Як ми працюємо",
    "Cómo trabajamos"
  ],
  "how.shoes": [
    "Бахилы у двери",
    "Бахіли біля дверей",
    "Cubrezapatos al entrar"
  ],
  "how.shoesText": [
    "Надеваем бахилы перед входом в квартиру.",
    "Одягаємо бахіли перед входом до квартири.",
    "Nos ponemos cubrezapatos antes de entrar."
  ],
  "how.floor": [
    "Пол и коридоры",
    "Підлога та коридори",
    "Suelos y pasillos"
  ],
  "how.floorText": [
    "Застилаем пол от коридора до места работы, прежде чем занести инструменты.",
    "Застеляємо підлогу від коридору до місця роботи, перш ніж занести інструменти.",
    "Protegemos el paso desde el pasillo hasta la zona de trabajo antes de traer las herramientas."
  ],
  "how.dust": [
    "Пылесборник под дрелью",
    "Пилозбірник під дрилем",
    "Recogepolvo bajo el taladro"
  ],
  "how.dustText": [
    "Пылесборник улавливает пыль при сверлении, чтобы она не оседала на мебели.",
    "Пилозбірник затримує пил під час свердління, щоб він не осідав на меблях.",
    "El recogepolvo atrapa los residuos al perforar para que no caigan sobre los muebles."
  ],
  "how.anchor": [
    "Крепёж под вашу стену",
    "Кріплення для вашої стіни",
    "Anclaje según la pared"
  ],
  "how.anchorText": [
    "Проверяем, что за облицовкой стены, и согласуем с вами цену монтажа.",
    "Перевіряємо, що за облицюванням стіни, і погоджуємо з вами ціну монтажу.",
    "Comprobamos qué hay detrás del acabado y confirmamos contigo el precio del montaje."
  ],
  "how.vacuum": [
    "Уборка пылесосом",
    "Прибирання пилососом",
    "Aspirado final"
  ],
  "how.vacuumText": [
    "Пылесосим место работы и убираем упаковку.",
    "Пилососимо місце роботи та прибираємо паковання.",
    "Aspiramos la zona de trabajo y retiramos los embalajes."
  ],
  "how.photos": [
    "Фотоотчёт",
    "Фотозвіт",
    "Informe con fotos"
  ],
  "how.photosText": [
    "Отправляем фотографии результата вам или вашему управляющему.",
    "Надсилаємо фотографії результату вам або вашому управителю.",
    "Te enviamos fotos del trabajo terminado a ti o a quien administre tu vivienda."
  ],
  "how.picker": [
    "Выберите тип стены",
    "Виберіть тип стіни",
    "Elige tu tipo de pared"
  ],
  "how.wood": [
    "Дерево",
    "Дерево",
    "Madera"
  ],
  "how.metal": [
    "Металл",
    "Метал",
    "Metal"
  ],
  "how.concrete": [
    "Бетон",
    "Бетон",
    "Hormigón"
  ],
  "how.woodWall": [
    "Гипсокартон на деревянном каркасе",
    "Гіпсокартон на дерев’яному каркасі",
    "Panel de yeso con montantes de madera"
  ],
  "how.woodAnchor": [
    "Шуруп по дереву",
    "Шуруп для дерева",
    "Tirafondo"
  ],
  "how.tv": [
    "Монтаж ТВ",
    "Монтаж ТВ",
    "Montaje de TV"
  ],
  "how.metalWall": [
    "Гипсокартон на металлическом каркасе",
    "Гіпсокартон на металевому каркасі",
    "Panel de yeso con montantes metálicos"
  ],
  "how.metalAnchor": [
    "Складной анкер",
    "Складаний анкер",
    "Anclaje basculante"
  ],
  "how.concreteWall": [
    "Бетонная стена",
    "Бетонна стіна",
    "Pared de hormigón"
  ],
  "how.concreteAnchor": [
    "Втулочный анкер",
    "Втулковий анкер",
    "Anclaje de expansión"
  ],
  "how.extra": [
    "На бетоне или металлическом каркасе монтаж стоит на $[W1a] больше за каждый ТВ.",
    "На бетоні або металевому каркасі монтаж коштує на $[W1a] більше за кожен ТВ.",
    "El hormigón y los montantes metálicos suman $[W1a] por TV."
  ],
  "coast.region": [
    "Юго-восток Флориды",
    "Південний схід Флориди",
    "Sureste de Florida"
  ],
  "coast.title": [
    "Где мы работаем",
    "Де ми працюємо",
    "Dónde trabajamos"
  ],
  "coast.base": [
    "Наша база в Hallandale Beach",
    "Наша база в Hallandale Beach",
    "Nuestra base en Hallandale Beach"
  ],
  "coast.help": [
    "Выберите город на доске или в списке. Мы добавим его в заявку.",
    "Оберіть місто на дошці або у списку. Ми додамо його до заявки.",
    "Elija una ciudad en el tablero o en la lista. La añadimos a su solicitud."
  ],
  "coast.beatA": [
    "Наша база: Hallandale Beach",
    "Наша база: Hallandale Beach",
    "Nuestra base: Hallandale Beach"
  ],
  "coast.beatB": [
    "Три округа. Один берег.",
    "Три округи. Один берег.",
    "Tres condados. Una costa."
  ],
  "coast.alt": [
    "Ореховая доска с береговой линией юго-востока Флориды от Homestead до Jupiter. Латунными штифтами отмечены города из списка.",
    "Горіхова дошка з береговою лінією південного сходу Флориди від Homestead до Jupiter. Латунними штифтами позначені міста зі списку.",
    "Tablero de nogal con la costa del sureste de Florida, de Homestead a Jupiter. Los pines de latón marcan las ciudades de la lista."
  ],
  "coast.picked": [
    "{city} уже в вашей заявке",
    "{city} уже у вашій заявці",
    "{city} ya está en su solicitud"
  ],
  "coast.request": [
    "К заявке",
    "До заявки",
    "Ir a la solicitud"
  ],
  "coast.guide": [
    "Услуги в городе",
    "Послуги в місті",
    "Servicios en la ciudad"
  ],
  "coast.whole": [
    "Весь берег",
    "Весь берег",
    "Toda la costa"
  ],
  "coast.skip": [
    "К списку городов",
    "До списку міст",
    "Ir a la lista de ciudades"
  ],
  "coast.here": [
    "база",
    "база",
    "base"
  ],
  "coast.show": [
    "Показать {county} на доске",
    "Показати {county} на дошці",
    "Mostrar {county} en el tablero"
  ],
  "coast.more": [
    "Нет вашего города? В форме заявки есть все {n}.",
    "Немає вашого міста? У формі заявки є всі {n}.",
    "¿No ve su ciudad? En el formulario están las {n}."
  ],
  "choose": [
    "Выберите…",
    "Оберіть…",
    "Elija…"
  ],
  "service1": [
    "Сборка мебели",
    "Збирання меблів",
    "Armado de muebles"
  ],
  "service2": [
    "Монтаж ТВ и навеска",
    "Монтаж ТВ і навішування",
    "TV y montaje en pared"
  ],
  "service3": [
    "Тяжёлое: поднять, переставить, занести",
    "Важке: підняти, переставити, занести",
    "Levantar y reacomodar objetos pesados"
  ],
  "service4": [
    "Мелкий ремонт",
    "Дрібний ремонт",
    "Reparaciones menores"
  ],
  "service5": [
    "Квартира к приезду и отъезду, подготовка к шторму",
    "Квартира до приїзду і від'їзду, підготовка до шторму",
    "Apertura, cierre de temporada y preparación para tormentas"
  ],
  "service6": [
    "Другое",
    "Інше",
    "Otra cosa"
  ],
  "service7": [
    "Setup Day: дом за один день",
    "Setup Day: дім за один день",
    "Setup Day: su casa en un día"
  ],
  "service8": [
    "Гардеробные и шкафы: установка",
    "Гардеробні та шафи: встановлення",
    "Clósets y roperos: instalación"
  ],
  "city13": [
    "Другое",
    "Інше",
    "Otra cosa"
  ],
  "page.title": [
    "Double Duty Crew | Услуги для квартир на юго-востоке Флориды",
    "Double Duty Crew | Послуги для квартир на південному сході Флориди",
    "Double Duty Crew | Apartamentos en el sureste de Florida"
  ]
};
let language = 'en';
const text = key => locales[key]?.[['ru','uk','es'].indexOf(language)] ?? english.get(key);
function setLanguage(code) {
  if (!['en','ru','uk','es'].includes(code)) return;
  language = code;
  document.documentElement.lang = form.dataset.lang = code;
  for (const node of all('[data-i18n]')) {
    const value = text(node.dataset.i18n);
    if (node.textContent !== value) node.textContent = value;
  }
  for (const node of all('[data-alt]')) node.alt = text(node.dataset.alt);
  for (const key of ['hi','sentH','sentP','sentEmail','sentCopy','sentCopied','sentOr','optin','sending','phoneErr','okH','okP']) {
    form.dataset[key] = text(key);
  }
  for (const button of all('[data-lang-switch]')) button.setAttribute('aria-pressed', String(button.dataset.langSwitch === code));
  if(form.elements.phone.validity.customError) form.elements.phone.setCustomValidity(text('phoneErr'));
  updatePlan();
}
for (const b of all('[data-lang-switch]')) b.addEventListener('click', () => {
  if (b.dataset.langSwitch === language) return;
  saveDraft();
  const low = $('#plan').getBoundingClientRect().top < innerHeight * .5;
  location.href = b.dataset.href + (low ? '#plan' : '');
});

// Reuse the small encoded photos for local previews.
const gallery = gallerySources();
for (const img of all('[data-asset]')) {
  img.srcset=gallery[img.dataset.asset]+' 1x';
  img.src='./'+img.dataset.asset;
}
for (const img of all('[data-reuse]')) {
  const source = $('img[src="./' + img.dataset.reuse + '.jpg"]');
  img.srcset = source.srcset;
  img.src = source.src;
}
{
  const chapters = all('[data-chapter]');
  const shots = all('[data-shot]');
  const desktop = matchMedia('(min-width:840px)');
  function layOut() {
    shots.forEach((shot,index) => {
      const picture = $('img',shot) || $('img',chapters[index]);
      if (desktop.matches) shot.append(picture);
      else chapters[index].prepend(picture);
    });
    paint();
  }
  let frame = 0;
  function paint(){
    frame = 0;
    if(desktop.matches) {
      const mid = innerHeight * .5;
      const active = chapters.findIndex(c => c.getBoundingClientRect().bottom > mid);
      shots.forEach((shot,i) => shot.toggleAttribute('data-current',i === (active<0 ? shots.length-1 : active)));
    }
  }
  function requestPaint(){ if(!frame) frame = requestAnimationFrame(paint); }
  layOut();
  desktop.addEventListener('change',layOut);
  window.addEventListener('scroll', requestPaint, { passive:true });
  window.addEventListener('resize', requestPaint);
}

  // Wall selection can also be changed by the visit planner.
  {
    const section = document.getElementById('how');
    const steps = section.querySelectorAll('.v2-how-step button');
    for (const button of steps) {
      button.addEventListener('click', () => {
        for (const step of steps) {
          const open = step === button && step.getAttribute('aria-expanded') !== 'true';
          step.setAttribute('aria-expanded', String(open));
          document.getElementById(step.getAttribute('aria-controls')).hidden = !open;
        }
      });
    }
    const wall = section.querySelector('[data-wall-current]');
    const buttons = wall.querySelectorAll('[data-wall-choice]');
    const bolt = wall.querySelector('.v2-wall-bolt');
    const toggle = wall.querySelector('.v2-wall-toggle');
    const motion = matchMedia('(prefers-reduced-motion: no-preference)');
    function setWall(kind, animate) {
      if (!['wood', 'metal', 'concrete'].includes(kind)) return;
      wall.dataset.wallCurrent = kind;
      for (const button of buttons) {
        button.setAttribute('aria-pressed', String(button.dataset.wallChoice === kind));
      }
      for (const result of wall.querySelectorAll('[data-wall-result]')) {
        result.hidden = result.dataset.wallResult !== kind;
      }
      if (!animate || !motion.matches || !bolt.animate) return;
      for (const el of [bolt, toggle]) el.getAnimations().forEach(animation => animation.cancel());
      bolt.animate([
        { transform: 'translateX(-132px)', opacity: 0 },
        { transform: 'translateX(-115px)', opacity: 1, offset: .16 },
        { transform: 'translateX(0)', opacity: 1 }
      ], { duration: 760, easing: 'cubic-bezier(.24,.66,.24,1)' });
      if (kind === 'metal') {
        toggle.animate([
          { transform: 'translate(276px,136.5px) rotate(-90deg) translate(-276px,-136.5px)', opacity: 0 },
          { transform: 'translate(276px,136.5px) rotate(-90deg) translate(-276px,-136.5px)', opacity: 0, offset: .45 },
          { transform: 'none', opacity: 1 }
        ], { duration: 780, easing: 'ease-in-out' });
      }
    }
    for (const button of buttons) {
      button.addEventListener('click', () => {
        const kind = button.dataset.wallChoice;
        setWall(kind, true);
        document.dispatchEvent(new CustomEvent('v2wall', { detail: kind }));
      });
    }
    document.addEventListener('v2setwall', event => setWall(event.detail, false));
    if ('IntersectionObserver' in window && motion.matches) {
      const observer = new IntersectionObserver(entries => {
        if (entries.some(entry => entry.isIntersecting)) {
          setWall(wall.dataset.wallCurrent, true);
          observer.disconnect();
        }
      }, { threshold: .35 });
      observer.observe(wall.querySelector('.v2-cutaway'));
    }
  }

// One visit. Quantities remain editable after a room is added. The minimum is
// applied after combining tasks, never per task or per room in the plan.
const builder = $('[data-calc]',form);
const kits = all('[data-kit]');
const fields = Object.fromEntries(all('input[data-key]',builder).map(input=>[input.dataset.key,input]));
const service = form.elements.service;
const notes = form.elements.details;
const groups = all('[data-group]',builder);
const usd = n=>'$'+n;
// Furniture volume discount: 3-4 pieces 5% off the assembly lines, 5 or more 10%, rounded to a dollar.
const PIECES = ['bed','twin','night','side','chair','dresser','desk','console','shelf','vanity','crib'];
// Assembly is priced by the model, so its prices read "from" until the box label is seen.
// What changes the price most is one tap under the line: the size of the bed, the drawers of the dresser.
let kinds = {};
const make = $('#v2-make');
function unit(item){
  const list=item.dataset.kinds?.split(',');
  return Number(list ? list[kinds[item.dataset.key]||0] : item.dataset.u ?? item.dataset.p);
}
const kindName = key => fields[key].dataset.kinds ? text('kind.'+key+(kinds[key]||0)) : '';
function volume(pieces,sum){
  const rate = pieces>=5 ? 10 : pieces>=3 ? 5 : 0;
  return {rate, off: Math.round(sum*rate/100)};
}
const volumeLine = (sum,v)=>text('kits.volume').replace('{sum}',usd(sum)).replace('{pct}',v.rate).replace('{off}',usd(v.off));
function showVolume(scope,sum,v){
  const note=$('[data-volume]',scope);
  note.hidden=!v.off;
  note.textContent=v.off ? volumeLine(sum,v) : '';
}
const getWall = ()=> $('input[name=wall]:checked',builder);
const selected = input => input.type==='number' ? Math.min(20, Math.max(0, Math.floor(Number(input.value)||0))) : Number(input.checked);
function put(input,n) {
  if(input.type==='number') input.value = Math.max(0,Math.min(20,Math.floor(n)));
  else input.checked=!!n;
}
let planned = '';
let activeServices = [];
// The rooms are a picture of the plan: a thing stands in the room while its line is in the plan.
// Two rooms can both need a dresser, so a line of two fills two rooms.
const tags = all('.v2-room input[data-task]');
const tagsOf = key => tags.filter(t=>t.dataset.task===key);
// The count each picture was last drawn for. A room fills by itself only when a count grows elsewhere,
// so a thing taken out of the picture stays out while more of the same are in the plan.
let drawn = {};
// Two rooms have a TV: the second one is its own line, with its own discount.
const countOf = key => selected(fields[key])+(key==='tv' ? selected(fields.second) : 0);
function setCount(key,n){
  put(fields[key],n);
  if(key==='tv') put(fields.second,n>1);
}
function tapTag(tag){
  const key=tag.dataset.task;
  setCount(key, countOf(key)+(tag.checked ? 1 : -1));
  drawn[key]=countOf(key);
  changePlan();
}
function furnishRooms(){
  for(const key of new Set(tags.map(t=>t.dataset.task))){
    const row=tagsOf(key), count=countOf(key);
    if(fields[key].dataset.kinds) for(const t of row) $('b',t.closest('label')).textContent=text('plan.from')+' '+usd(unit(fields[key]));
    let on=row.filter(t=>t.checked).length;
    for(const t of [...row].reverse()) if(on>count && t.checked){t.checked=false;on--;}
    let grew=count-(drawn[key]||0);
    for(const t of row) if(grew>0 && on<count && !t.checked){t.checked=true;on++;grew--;}
    drawn[key]=count;
  }
  // One nightstand stands on the right; the pair is in the picture once two are in the plan.
  $('[data-layer=night2]').classList.toggle('on',$('[data-kit=bed] [data-task=night]').checked && countOf('night')>1);
  for(const tab of all('[data-tab],[data-style]')){
    const n=kits.filter(k=>k.dataset.kit===tab.dataset.style || roomOf(k)===tab.dataset.tab).reduce((sum,k)=>sum+all('input:checked',k).length,0);
    const badge=$('[data-count]',tab);
    badge.hidden=!n;
    badge.textContent=n||'';
  }
}
// A room can come in several styles: the tab opens the style that was seen last.
const roomOf = kit => kit.dataset.room || kit.dataset.kit;
const seen = {};
function showRoom(name,style=seen[name]){
  const row=kits.filter(k=>roomOf(k)===name);
  const open=row.find(k=>k.dataset.kit===style) || row[0];
  seen[name]=open.dataset.kit;
  for(const kit of kits)kit.hidden=kit!==open;
  $('.v2-styles').hidden=row.length<2;
  $('.v2-watch').hidden=!open.dataset.film;
  for(const b of all('[data-style]'))b.setAttribute('aria-pressed',String(b.dataset.style===open.dataset.kit));
  for(const tab of all('[data-tab]'))tab.setAttribute('aria-pressed',String(tab.dataset.tab===name));
}
// The lines of the visit under the room: the same fields as in the full list, so either place can change them.
function drawPicked(rows){
  const list=$('[data-visit-lines]');
  const held=list.contains(document.activeElement) ? document.activeElement.dataset : null;
  list.hidden=list.parentNode.hidden=!rows.length;
  list.replaceChildren(...rows.map(({key,label,quantity,cost,many,kinds:choices})=>{
    const li=document.createElement('li');
    const name=document.createElement('span');
    name.textContent=label;
    const price=document.createElement('b');
    price.textContent=cost;
    const button=(step,sign,hint)=>{
      const b=document.createElement('button');
      b.type='button';
      b.dataset.line=key;
      b.dataset.by=step;
      b.dataset.ev='line';
      b.textContent=sign;
      b.setAttribute('aria-label',text(hint)+': '+label);
      return b;
    };
    const tools=document.createElement('span');
    tools.className='v2-line-tools';
    if(many){
      const n=document.createElement('span');
      n.textContent=quantity;
      tools.append(button(-1,'−','plan.less'),n,button(1,'+','plan.more'));
    } else tools.append(button(-1,'×','plan.less'));
    li.append(name,price,tools);
    if(choices){
      const row=document.createElement('span');
      row.className='v2-kinds';
      row.role='group';
      row.setAttribute('aria-label',label);
      for(let i=0;i<choices;i++){
        const b=document.createElement('button');
        b.type='button';
        b.dataset.line=key;
        b.dataset.by='k'+i;
        b.dataset.ev='kind';
        b.setAttribute('aria-pressed',String(i===(kinds[key]||0)));
        b.textContent=text('kind.'+key+i);
        row.append(b);
      }
      li.append(row);
    }
    return li;
  }));
  if(held?.line) ($('[data-line="'+held.line+'"][data-by="'+held.by+'"]',list) || $('button',list))?.focus({preventScroll:true});
}
function planSnapshot(){
  const values = {};
  for(const [k,input] of Object.entries(fields)) if(selected(input)) values[k]=selected(input);
  return {values,kinds:{...kinds},make:make.value,wall:getWall().value,tags:tags.map(t=>Number(t.checked))};
}
function restorePlan(data) {
  // A draft from before the rooms has no tags: the rooms are then furnished from its values.
  const placed = data?.tags?.length===tags.length ? data.tags : null;     // the rooms have changed since: furnish them anew
  tags.forEach((t,i)=>{t.checked=!!placed?.[i];});
  for(const [k,input] of Object.entries(fields)) put(input,Number(data?.values?.[k])||0);
  // Before the sizes the bed was a king, so an older draft keeps it.
  const saved = data?.kinds || {bed:data?.values?.bed ? 1 : 0};
  kinds = {};
  for(const [k,input] of Object.entries(fields)) if(input.dataset.kinds?.split(',')[saved[k]]) kinds[k]=Number(saved[k]);
  make.value = typeof data?.make==='string' ? data.make.slice(0,80) : '';
  drawn = {};
  if(placed) for(const k of Object.keys(fields)) drawn[k]=countOf(k);
  const wall = all('input[name=wall]',builder).find(el=>el.value===data?.wall) || $('input[name=wall]',builder);
  wall.checked = true;
  document.dispatchEvent(new CustomEvent('v2setwall',{detail:wall.value}));
  updatePlan();
}
function resetPlan(){
  service.selectedIndex=0;
  restorePlan(null);
  groups.forEach(g=>g.open=false);
  for (const point of all('[data-city]')) point.removeAttribute('aria-current');
}
function planDetails() {return [planned,notes.value.trim()].filter(Boolean).join('\n');}
function validateNotes(){
  const long=planDetails().length>600;
  $('[data-i18n="plan.limit"]').hidden=!long;
  notes.setCustomValidity(long?text('plan.limit'):'');
  if(long) $('.v2-more-info').open=true;     // the browser cannot point at a field in a closed fold
}
function show(root,key,on){$('[data-i18n="'+key+'"]',root).hidden=!on;}
function updatePlan(sync=false) {
  const wall = getWall();
  fields.second.disabled = !fields.tv.checked;
  if (fields.second.disabled) fields.second.checked=false;
  furnishRooms();
  const costs=[], lines=[], rows=[];
  activeServices=[];
  let check=false, pieces=0, assembly=0;
  for (const [i,group] of groups.entries()){
    let cost=0, count=0, uncertain=false;
    for (const item of all('[data-key]',group)) {
      const quantity=selected(item);
      if (item.type==='number') {
        const buttons=all('button',item.parentNode);
        buttons[0].disabled=quantity===0;
        buttons[1].disabled=quantity>=20;
      }
      if (!quantity) continue;
      const next=item.dataset.next;     // each one after the first can cost less
      const from=PIECES.includes(item.dataset.key);
      let amount = next ? unit(item)+(quantity-1)*Number(next) : quantity * unit(item);
      let label=text($('[data-i18n]',item.closest('.v2-line')).dataset.i18n);
      const name=label;     // the wall is chosen right under the lines, so the line itself stays short
      if(item===fields.tv || item===fields.second){
        amount=unit(fields.tv)+Number(wall.dataset.p)-(item.hasAttribute('data-second') ? Number(builder.dataset.off) : 0);
        if (item===fields.tv) label+=' ('+text('how.'+wall.value+'Wall')+')';
      }
      if (item===fields.home || item===fields.other) uncertain=true;
      if(from){pieces+=quantity;assembly+=amount;}
      if(item.dataset.kinds) label+=', '+kindName(item.dataset.key).replace(/^(?!King)./,c=>c.toLowerCase());
      cost+=amount;
      count+=quantity;
      const price=amount ? (from?text('plan.from')+' ':'')+usd(amount) : '';
      lines.push(label+(quantity>1?' ×'+quantity:'')+(price?' '+price:''));
      rows.push({key:item.dataset.key,label:name,quantity,cost:price,many:item.type==='number',kinds:item.dataset.kinds?.split(',').length});
    }
    if(count) activeServices.push(i+1);
    costs.push(cost);
    check ||= uncertain;
    $('[data-subtotal]',group).textContent = uncertain?'…':cost ? usd(cost) : '';
  }
  if(sync || activeServices.length) service.selectedIndex = activeServices.length>1 ? service.options.length-1 : activeServices[0]||0;
  const saved=volume(pieces,assembly);
  if(saved.off) lines.push(volumeLine(assembly,saved));
  const subtotal=costs.reduce((a,b)=>a+b,0)-saved.off;
  // With furniture assembly in the visit the minimum is the furniture one.
  const floor=Number(pieces ? builder.dataset.minFurniture : builder.dataset.min);
  const total=subtotal ? Math.max(floor,subtotal) : 0;
  const hasTasks=!!activeServices.length;
  const summary=$('.v2-summary');
  drawPicked(rows);
  $('[data-wall-pick]').hidden=!fields.tv.checked;
  // The rooms already say which service it is.
  $('.v2-service',form).hidden=hasTasks;
  for(const chip of all('[data-chip]')) chip.setAttribute('aria-pressed',String(!!selected(fields[chip.dataset.chip])));
  for (const o of service.options) if(o.index) o.disabled=activeServices.length>0 && o.index!==service.selectedIndex;
  const quoteOnly=!hasTasks && !!service.value;
  check ||= quoteOnly;
  const amount=$('[data-total]',summary);
  amount.hidden=check||!hasTasks;
  amount.value=usd(total);
  show(summary,'plan.from',!amount.hidden && pieces>0);
  $('[data-make]').hidden=!pieces;
  show(summary,'plan.check',check);
  show(summary,'plan.empty',!hasTasks&&!check);
  show(summary,'plan.note',!hasTasks&&!check);
  show(summary,'plan.checkNote',check);
  show(summary,'kits.minimum',!check && subtotal>0 && subtotal<floor);
  showVolume(summary,assembly,check ? {off:0} : saved);
  $('[data-clear]',builder).hidden=!hasTasks&&!check;
  planned=hasTasks ? [text('plan.kicker'),...lines,pieces&&make.value.trim()?text('make.line')+': '+make.value.trim():'',check?text('plan.check'):text('kits.total')+' '+(pieces?text('plan.from')+' ':'')+usd(total)].filter(Boolean).join('\n') : '';
  validateNotes();
}
function changePlan(sync=true){
  updatePlan(sync);
  $('#v2-sent').hidden=true;
  saveDraft();
}
for(const tab of all('[data-tab]')) tab.addEventListener('click',()=>showRoom(tab.dataset.tab));
for(const b of all('[data-style]')) b.addEventListener('click',()=>showRoom('bed',b.dataset.style));
// The film of the open room: nothing is fetched before the tap, and closing drops the download.
const reel=$('#v2-reel'), screen=$('video',reel);
$('.v2-watch').addEventListener('click',()=>{
  const kit=kits.find(k=>!k.hidden);
  // A phone held upright gets the 4:5 cut once the room has one (data-tall).
  const tall='tall' in kit.dataset && matchMedia('(max-width:640px) and (orientation:portrait)').matches;
  const src='/rooms/film/'+kit.dataset.film+(tall?'-tall':'-wide');
  $('#v2-reel-title').textContent=$('[data-tab][aria-pressed=true] [data-i18n]').textContent;
  reel.classList.toggle('tall',tall);
  screen.poster=src+'.webp';
  screen.src=src+'.mp4';
  reel.showModal();
  if(!motionOff.matches) screen.play().catch(()=>{});
});
for(const b of all('[data-film-close]')) b.addEventListener('click',()=>reel.close());
reel.addEventListener('click',event=>{ if(event.target===reel) reel.close(); });
reel.addEventListener('close',()=>{ screen.pause(); screen.removeAttribute('src'); screen.load(); });
for(const chip of all('[data-chip]')) chip.addEventListener('click',()=>{
  const field=fields[chip.dataset.chip];
  put(field,selected(field)?0:1);
  if(field===fields.first && !field.checked) put(fields.extra,0);
  changePlan();
  // Another task has no price without words, so its field opens at once.
  if(field===fields.other && field.checked){
    $('.v2-more-info').open=true;
    notes.focus();
  }
});
$('[data-visit-lines]').addEventListener('click',e=>{
  const b=e.target.closest('[data-line]');
  if(!b) return;
  const field=fields[b.dataset.line];
  if(b.dataset.by[0]==='k'){
    kinds[b.dataset.line]=Number(b.dataset.by[1]);
    return changePlan();
  }
  put(field,selected(field)+Number(b.dataset.by));
  field.dispatchEvent(new Event('input',{bubbles:true}));
});
for(const btn of all('[data-pick]')) btn.addEventListener('click',()=>{
  const key=btn.dataset.pick;
  const index=groups.findIndex(g=>g.dataset.group===key);
  const initial={tv:'tv',lift:'lift',fix:'first',home:'home'}[key];
  if(initial) fields[initial].checked=true;
  else if(!activeServices.length)service.selectedIndex=index+1;
  groups.forEach((g,i)=>g.open=i===index);
  showRoom(key==='furniture'?'bed':'media');
  changePlan(!!initial);
});
builder.addEventListener('click',e=>{
  const btn=e.target.closest('[data-step]');
  if (!btn) return;
  const input=$('input',btn.parentNode);
  put(input,selected(input)+Number(btn.dataset.step));
  input.dispatchEvent(new Event('input',{bubbles:true}));
});
builder.addEventListener('input',e=>{
  const input=e.target;
  if(input.dataset.task) return tapTag(input);
  if(input.type==='number' && input.value!=='') put(input,selected(input));
  if(input===make) return changePlan(false);
  if(input===fields.extra && selected(input)) fields.first.checked=true;
  if(input===fields.first && !input.checked) put(fields.extra,0);
  if(input.name==='wall')document.dispatchEvent(new CustomEvent('v2setwall',{detail:input.value}));
  changePlan();
});
builder.addEventListener('focusout',e=>{if(e.target.type==='number')put(e.target,selected(e.target));});
$('[data-clear]').addEventListener('click',()=>{
  for(const item of Object.values(fields))put(item,0);
  kinds={};
  make.value='';
  changePlan();
});
notes.addEventListener('input',validateNotes);
document.addEventListener('v2wall',e=>{
  const wall=all('input[name=wall]',builder).find(i=>i.value===e.detail);
  if (wall){wall.checked=true;changePlan(false);}
});
service.addEventListener('change',()=>{
  const index=service.selectedIndex;
  groups.forEach((g,i)=>g.open=(i+1===index || activeServices.includes(i+1)));
  if (activeServices.length && index!==service.options.length-1 && !activeServices.includes(index)) {
    const choice=['','','tv','lift','first','home','other'][index];
    if(choice)fields[choice].checked=true;
  }
  changePlan(false);
});
setLanguage(document.documentElement.lang);

// Keep the draft format shared by the live service, city and language pages.
// Consent and the verification token must never be saved with the draft.
function saveDraft() {
  const f = document.getElementById('qform');
  const draft = { t: Date.now(), plan: planSnapshot() };
  for (const key of ['details', 'building', 'name', 'phone']) draft[key] = f.elements[key].value;
  draft.service = f.elements.service.selectedOptions[0]?.dataset.key || 0;
  draft.when = f.elements.when.selectedIndex;
  const c = f.elements.city;
  if (c.selectedIndex > 0) { if (c.selectedIndex === c.options.length - 1) draft.cityOther = 1; else draft.cityName = c.value; }
  // What was typed, tapped and counted on the inner pages stays theirs (ask.js); this page's words go under an empty name.
  let old = {};
  try { old = JSON.parse(localStorage.getItem('ddc_draft')) || {}; } catch {}
  draft.notes = { ...old.notes, '': draft.details };
  draft.items = old.items;
  draft.list = old.list;
  try { localStorage.setItem('ddc_draft', JSON.stringify(draft)); } catch {}
}

{
  const form = document.getElementById('qform');
  const d = form.dataset;
  const sent = document.getElementById('v2-sent');
  const message = sent.querySelector('[data-message]');
  const copy = sent.querySelector('[data-copy]');
  const submit = form.querySelector('button[type="submit"]');
  const phone = form.elements.phone;
  const mobile = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent)
    || (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1);
  let busy = false;
  let copyTimer;

  function read(key) {
    try { return JSON.parse(localStorage.getItem(key)); } catch { return null; }
  }
  function clearDraft() {
    try { localStorage.removeItem('ddc_draft'); } catch {}
  }
  function loadDraft() {
    const draft = read('ddc_draft');
    form.elements.optin.checked = false;
    if (!draft?.t) return;
    if (Date.now() - draft.t > 7 * 864e5) return clearDraft();
    for (const key of ['building', 'name', 'phone']) {
      if (typeof draft[key] === 'string') form.elements[key].value = draft[key];
    }
    // Words typed on another page belong to that page's request. A draft with neither notes nor a plan is an old one that mixed them.
    notes.value = draft.notes?.[''] ?? (draft.plan ? draft.details : '') ?? '';
    // The service is saved by its key; a number is a draft from before the keys, and the first six places have not changed here.
    const options = [...form.elements.service.options];
    const picked = typeof draft.service === 'string' ? options.findIndex(o => o.dataset.key === draft.service) : draft.service;
    if (picked > 0 && (typeof draft.service === 'string' || picked < 7)) form.elements.service.selectedIndex = picked;
    const when = form.elements.when;
    if (Number.isInteger(draft.when) && when.options[draft.when]) when.selectedIndex = draft.when;
    const c = form.elements.city;
    if (draft.cityOther) c.selectedIndex = c.options.length - 1;
    else if (draft.cityName) [...c.options].forEach((o, i) => { if (i && o.value === draft.cityName) c.selectedIndex = i; });
    phone.setCustomValidity('');
    restorePlan(draft.plan ?? null);
  }
  // The board in coast.js reads the city from the form; a restored draft sets it without a change event.
  const restored = () => { loadDraft(); document.dispatchEvent(new CustomEvent('v2draft')); };
  restored();
  window.addEventListener('pageshow', e => { if (e.persisted) restored(); });
  phone.addEventListener('input', () => phone.setCustomValidity(''));
  for (const event of ['change', 'input']) {
    form.addEventListener(event, () => {
      sent.hidden = true;
      saveDraft();
    });
  }

  // Preserve the original attribution keys, expiry and conversion identifiers.
  const keys = ['gclid', 'gbraid', 'wbraid', 'fbclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  const query = new URLSearchParams(location.search);
  let saved = read('ddc_attr');
  if (keys.some(k => query.get(k))) {
    saved = { at: Date.now() };
    for (const key of keys) if (query.get(key)) saved[key] = query.get(key).slice(0, 200);
    try { localStorage.setItem('ddc_attr', JSON.stringify(saved)); } catch {}
  }
  const attr = {};
  if (saved?.at && Date.now() - saved.at < 90 * 864e5) {
    for (const key of keys) if (saved[key]) attr[key] = saved[key];
    attr.click_at = saved.at;
  }

  function track(event, id) {
    const lead = event === 'lead';
    if (lead && !id) return;
    try { document.dispatchEvent(new CustomEvent('ddc:track', { detail: { name: event, id } })); } catch {}
    // Only real contact actions count as contacts in Google and Meta; every other
    // click goes to the behaviour tracker through the ddc:track event above.
    if (!lead && !['sms', 'call', 'email'].includes(event)) return;
    try {
      window.gtag?.('event', lead ? 'generate_lead' : 'contact_' + event);
      const conversion = lead ? window.ddcAds?.lead : event === 'call' && window.ddcAds?.call;
      if (conversion) window.gtag?.('event', 'conversion', id
        ? { send_to: conversion, transaction_id: id } : { send_to: conversion });
    } catch {}
    try {
      if (lead) window.fbq?.('track', 'Lead', {}, { eventID: id });
      else if (['sms', 'call', 'email'].includes(event)) window.fbq?.('track', 'Contact');
    } catch {}
  }
  document.addEventListener('click', e => {
    const link = e.target.closest?.('[data-ev]');
    if (link) track(link.dataset.ev);
  });

  // Turnstile starts on first use. A new token is required for every POST,
  // including retries when the server's reply was lost.
  const onlineForm = /^https?:$/.test(location.protocol) && d.api && d.sitekey;
  const holder = form.querySelector('[data-ts]');
  let widget = null;
  let loading = false;
  let token = '';
  let waiting;
  function verified(value) {
    token = value;
    waiting?.(value);
  }
  function render() {
    loading = false;
    if (widget !== null) return;
    try {
      widget = window.turnstile.render(holder, {
        sitekey: d.sitekey,
        size: holder.clientWidth && holder.clientWidth < 300 ? 'compact' : 'flexible',
        appearance: 'interaction-only',
        callback: verified,
        'expired-callback': () => { token = ''; },
        'error-callback': () => { verified(''); return true; },
        'timeout-callback': () => verified('')
      });
    } catch { verified(''); }
  }
  function startCheck() {
    if (!onlineForm || loading || widget !== null) return;
    if (window.turnstile?.render) return render();
    loading = true;
    window.ddcTs = render;
    const script = document.createElement('script');
    script.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=ddcTs';
    script.async = true;
    script.onerror = () => { loading = false; script.remove(); verified(''); };
    document.head.append(script);
  }
  form.addEventListener('focusin', startCheck);
  function getToken() {
    if (!onlineForm || token) return Promise.resolve(token);
    return new Promise(resolve => {
      const timer = setTimeout(() => verified(''), 12000);
      waiting = value => {
        clearTimeout(timer);
        waiting = null;
        resolve(value);
      };
      startCheck();
    });
  }
  // photos.js sends pictures before the request, each with a check of its own.
  window.ddcHuman = cb => {
    if (!onlineForm) return cb('');
    const timer = setTimeout(() => verified(''), 45000);
    const give = value => { clearTimeout(timer); waiting = null; token = ''; try { if (value && widget !== null) window.turnstile.reset(widget); } catch {} cb(value); };
    if (token) return give(token);
    waiting = give;
    startCheck();
  };
  {
    const row = form.querySelector('[data-photos]');
    const load = () => {
      const style = document.createElement('link'), script = document.createElement('script');
      style.rel = 'stylesheet'; style.href = '/photos.css?v=' + row.dataset.v; script.src = '/photos.js?v=' + row.dataset.v;
      document.head.append(style, script);
    };
    if (window.IntersectionObserver) {
      const near = new IntersectionObserver(seen => { if (seen.some(e => e.isIntersecting)) { near.disconnect(); load(); } }, { rootMargin: '900px 0px' });
      near.observe(row);
    } else load();
  }
  async function post(body) {
    const proof = await getToken();
    if (!proof) return null;
    token = '';
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 10000);
    try {
      const res = await fetch(d.api, {
        method: 'POST', signal: controller.signal,
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ ...body, token: proof })
      });
      return res.ok ? await res.json() : null;
    } finally { clearTimeout(timer); }
  }

  function display(success) {
    sent.querySelector('[data-success]').hidden = !success;
    sent.querySelector('[data-fallback]').hidden = success;
    sent.hidden = false;
    sent.scrollIntoView({ block: 'nearest' });
  }
  function fallback(body) {
    const where = [body.city, body.building].filter(Boolean).join(', ');
    const contact = [body.name, body.phone].filter(Boolean).join(', ');
    message.value = [d.hi, [body.service, where].filter(Boolean).join(' — '), body.when, body.details, body.photos && window.ddcPhotos.url(),
      '— ' + contact, body.optin && d.optin].filter(Boolean).join('\n');
    const encoded = encodeURIComponent(message.value);
    const sms = 'sms:' + d.phone + '?&body=' + encoded;
    sent.querySelector('[data-msg-email]').href = 'mailto:' + d.email + '?subject='
      + encodeURIComponent(body.service || 'Quote request') + '&body=' + encoded;
    sent.querySelector('[data-msg-sms]').href = sms;
    copy.textContent = d.sentCopy;
    display(false);
    if (mobile) {
      track('sms');
      location.href = sms;
    }
  }
  copy.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(message.value); }
    catch {
      message.select();
      try { if (!document.execCommand('copy')) return; } catch { return; }
    }
    copy.textContent = d.sentCopied;
    clearTimeout(copyTimer);
    copyTimer = setTimeout(() => { copy.textContent = d.sentCopy; }, 2000);
  });

  function payload() {
    const data = new FormData(form);
    const value = key => String(data.get(key) || '').trim();
    return {
      phone: value('phone'), name: value('name'), service: value('service'),
      city: value('city'), building: value('building'), when: value('when'),
      details: planDetails().trim(), optin: !!data.get('optin'), website: value('website'),
      lang: d.lang, page: location.pathname, attr, path: window.ddcPath?.(), photos: window.ddcPhotos?.ref()
    };
  }
  function setBusy(active) {
    busy = active;
    submit.disabled = active;
    submit.querySelector('[data-send-label]').hidden = active;
    submit.querySelector('[data-sending-label]').hidden = !active;
    form.setAttribute('aria-busy', String(active));
  }
  form.addEventListener('submit', async e => {
    e.preventDefault();
    if (busy) return;
    let body = payload();
    const digits = body.phone.replace(/\D/g, '').replace(/^1(?=\d{10}$)/, '');
    phone.setCustomValidity(/^[2-9]\d{2}[2-9]\d{6}$/.test(digits) ? '' : d.phoneErr);
    if (!form.reportValidity()) return;
    sent.hidden = true;
    setBusy(true);
    // Photos still on their way finish first, so the request carries them; no longer than 20 seconds.
    if (window.ddcPhotos) await new Promise(done => window.ddcPhotos.settled(20000, done));
    body = payload();
    const result = await post(body).catch(() => null);
    setBusy(false);
    token = '';
    try { if (widget !== null) window.turnstile.reset(widget); } catch { widget = null; }
    if (body.website) return;
    if (!result?.ok || !result.id) return fallback(body);
    track('lead', result.id);
    sent.querySelector('[data-ok-photo]').hidden = !!body.photos;
    // A slow connection must not discard edits made since the submit click.
    if (JSON.stringify(body) === JSON.stringify(payload())) {
      form.reset();
      resetPlan();
      clearDraft();
    }
    window.ddcPhotos?.sent();
    message.value = '';
    sent.querySelector('[data-msg-email]').removeAttribute('href');
    sent.querySelector('[data-msg-sms]').removeAttribute('href');
    display(true);
  });
}

// The first frame and all non-WebGL paths use the intact photograph.
{
  const stage = $('.v2-scene');
  const poster = $('#v2-room');
  const clean = $('#v2-plate');
  const canvas = $('#v2-film');
  const replay = $('[data-replay]');
  const compare = $('[data-compare]');
  const network = navigator.connection;
  let raf = 0, disposeTimer, disposed = false, film, waiting = false, asked = false;
  const still = () => motionOff.matches && !asked;   // Reduce Motion: nothing plays by itself; a press on Replay is the visitor's own ask
  const stop = () => {
    cancelAnimationFrame(raf);
    stage.classList.remove('v2-playing','v2-armed');
    replay.disabled=false;
    clearTimeout(disposeTimer);
    disposeTimer=setTimeout(()=>{ film?.release(); film=null; },45000);
  };
  function before(on){
    compare.setAttribute('aria-pressed',String(on));
    stage.classList.toggle('v2-before',on);
  }
  compare.addEventListener('click',()=>{
    stop();
    before(compare.getAttribute('aria-pressed')!=='true');
  });
  stage.addEventListener('focusin',e=>{if(e.target.matches('.v2-chip')) {stop();before(false);}});
  motionOff.addEventListener('change',()=>{asked=false;stop();replay.hidden=disposed;});
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
  canvas.addEventListener('webglcontextlost',()=>{disposed=true;stop();replay.hidden=true;});
  async function loadThree(){
    // Remove data-packed-three on <html> to use the site's sibling ESM.
    // The portable version includes the same Three.js exports for file://.
    if(!document.documentElement.hasAttribute('data-packed-three') || !('DecompressionStream' in window)){
      return import('./three.module.min.js');
    }
    const bytes = Uint8Array.from(atob(packedThree()),c=>c.charCodeAt(0));
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    const url = URL.createObjectURL(new Blob([await new Response(stream).arrayBuffer()],{type:'text/javascript'}));
    try {return await import(url);} finally {URL.revokeObjectURL(url);}
  }
  function build(T,gl){
    const scene = new T.Scene();
    const camera = new T.PerspectiveCamera(51.305,2720/1530,.03,40);
    camera.position.set(3.0134,1.2746,3.6319);
    camera.lookAt(camera.position.clone().add(new T.Vector3(-.6373,-.0736,-.7671)));
    camera.updateMatrixWorld();
    const renderer = new T.WebGLRenderer({canvas,context:gl,alpha:true,antialias:true,powerPreference:'low-power'});
    const width = Math.min(1792,Math.round(canvas.getBoundingClientRect().width*Math.max(1.3,Math.min(2,devicePixelRatio))));
    renderer.setSize(width,Math.round(width*9/16),false);
    renderer.outputColorSpace=T.SRGBColorSpace;
    scene.add(new T.HemisphereLight(0xfff8eb,0xedc7a3,1.47));
    const sun=new T.DirectionalLight(0xffe4bd,2.65);
    sun.position.set(-4,5,2.3);
    scene.add(sun);
    const rim=new T.DirectionalLight(0xfffcf5,.68);
    rim.position.set(2,1,-3);
    scene.add(rim);

    // Grain follows the board. Low-frequency growth curves and fine open
    // pores share a seeded pattern so a replay looks exactly the same.
    let seed=11;
    const rand=()=>((seed=seed*16807%2147483647)/2147483647);
    const maps=[];
    function texture(w,h,draw) {
      const c=document.createElement('canvas');
      c.width=w;c.height=h;
      draw(c.getContext('2d'),w,h);
      const map=new T.CanvasTexture(c);
      map.colorSpace=T.SRGBColorSpace;
      maps.push(map);
      return map;
    }
    function walnut(vertical,tint) {
      const grain=texture(512,512,(ctx,w,h)=>{
        if (vertical){ctx.translate(w,0);ctx.rotate(Math.PI/2);}
        ctx.fillStyle='#905738';ctx.fillRect(0,0,w,h);
        for(let y=-12;y<534;y+=.46){
          const depth=(Math.sin(y*.071)+Math.sin(y*.232)*.34)*2.8;
          ctx.beginPath();
          for(let x=0;x<=w;x+=8) {
            const v=y+depth*Math.sin(x*.009+y*.018)+2*Math.cos(x*.016-y*.029)+rand()*.72;
            if(x===0)ctx.moveTo(x,v);else ctx.lineTo(x,v);
          }
          ctx.strokeStyle=rand()>.56?'#fac796':'#321508';
          ctx.globalAlpha=.045+rand()*.25;
          ctx.lineWidth=.2+rand()*1.6;ctx.stroke();
        }
        ctx.globalAlpha=.15;
        for(let j=0;j<6000;j++){ctx.fillStyle=rand()<.6?'#2b170f':'#f8bd82';ctx.fillRect(rand()*w,rand()*h,rand()*7,.46);}
      });
      return new T.MeshStandardMaterial({map:grain,color:tint,roughness:.53});
    }
    const oak=walnut(false,0xf3e8d9), doors=walnut(true,0xede3de), sides=walnut(true,0xbfae9d);
    const mat=(color,roughness=.48,metalness=0)=>new T.MeshStandardMaterial({color,roughness,metalness});
    const dark=mat(0x211f1f,.38,.35),black=mat(0x111113,.36),iron=mat(0xa19c91,.25,.62),pin=mat(0xe8bd83);
    const block=new T.BoxGeometry(),plane=new T.PlaneGeometry();
    const moves=[];
    function mesh(geometry,material,pos,size,parent=scene) {
      const node=new T.Mesh(geometry,material);
      node.position.set(...pos);
      node.scale.set(...size);
      parent.add(node);
      return node;
    }
    const box=(m,at,size,p)=>mesh(block,m,at,size,p);
    function group(at,parent=scene) {
      const g=new T.Group();g.position.set(...at);parent.add(g);return g;
    }
    // Parts start further out than the bare choreography, so the assembly reads at a glance.
    const FLY=1.7;
    const clamp=n=>Math.max(0,Math.min(1,n));
    const settle=n=>n*n*n*(10+n*(-15+n*6));
    function move(node,time,span,delta,turn=[0,0,0],lift=0){
      const base=node.position.clone(),angles=node.rotation.clone();
      moves.push(t=>{
        node.visible=t>=time;
        if(!node.visible)return;
        const u=clamp((t-time)/span),left=1-settle(u);
        node.position.set(base.x+delta[0]*FLY*left,base.y+delta[1]*FLY*left+lift*FLY*Math.sin(Math.PI*u),base.z+delta[2]*FLY*left);
        node.rotation.set(angles.x+turn[0]*left,angles.y+turn[1]*left,angles.z+turn[2]*left);
        const grow=.01+.99*settle(clamp(u*4.4));
        node.scale.setScalar(grow);
      });
    }
    function board(m,at,size,time,span,from,turn,arc=0){
      const g=group(at);box(m,[0,0,0],size,g);move(g,time,span,from,turn,arc);return g;
    }
    const ao=texture(128,128,ctx=>{
      const gradient=ctx.createRadialGradient(64,64,1,64,64,64);
      gradient.addColorStop(0,'#201007');gradient.addColorStop(.42,'#26170db0');gradient.addColorStop(1,'#32160500');
      ctx.fillStyle=gradient;ctx.fillRect(0,0,128,128);
    });
    function shadow(at,size,opacity,start,onFloor) {
      const material=new T.MeshBasicMaterial({map:ao,transparent:true,depthWrite:false,opacity:0});
      const shade=mesh(plane,material,at,[...size,1]);
      if(onFloor)shade.rotation.x=-Math.PI/2;
      moves.push(t=>material.opacity=opacity*settle(clamp((t-start)/.55)));
    }
    shadow([.94,-.271,-.27],[2.98,1.15],.46,.17,true);
    shadow([.91,1.394,-.57],[2.52,1.59],.45,.42,false);
    shadow([.88,.797,-.57],[1.64,.22],.48,1.15,false);
    // The mount, screen and speaker use physically separate moving parts.
    for(const y of [1.32,1.59])board(dark,[.83,y,-.548],[.82,.076,.04],.01,.46,[0,.06,.22]);
    for(const x of [.53,1.12])board(iron,[x,1.46,-.532],[.047,.44,.04],.08,.44,[0,-.1,.21]);
    const screen=group([.833,1.441,-.495]);
    box(black,[0,0,-.021],[1.62,.967,.042],screen);
    const glass=new T.Texture(poster);
    glass.colorSpace=T.SRGBColorSpace;
    glass.needsUpdate=true;maps.push(glass);
    const face=new T.PlaneGeometry(1.601,.948);
    const uv=face.attributes.uv;
    [[367,111],[494,97],[368,185],[494,192]].forEach(([x,y],i)=>uv.setXY(i,x/680,1-y/382.5));
    mesh(face,new T.MeshBasicMaterial({map:glass}),[0,0,.001],[1,1,1],screen);
    move(screen,.08,1.11,[-.51,-.63,.62],[-.16,.37,-.025],.12);
    board(dark,[.84,.847,-.453],[1.10,.066,.094],.95,.55,[-.22,-.16,.34],[.09,.12,0]);

    // Cabinet origin is the lower left front corner. Only the feet extend
    // below zero. All dimensions and animation offsets are in metres.
    const leg=new T.CylinderGeometry(.024,.019,.27,18);
    const peg=new T.CylinderGeometry(.012,.012,.096,12);
    const shaft=new T.CylinderGeometry(.009,.009,.12,14);
    const cap=new T.CylinderGeometry(.024,.024,.015,24);
    let i=0;
    for(const x of [.15,1.65])for(const z of [-.078,-.47]){
      const g=group([x,-.135,z]);
      mesh(leg,sides,[0,0,0],[1,1,1],g);
      box(dark,[0,-.13,0],[.038,.009,.038],g);
      const start=.03+i++*.055;
      move(g,start,.53,[x<1?-.47:.46,.4,.28],[.16,0,x<1?.33:-.33]);
      shadow([x,-.269,z],[.24,.19],.7,start+.14,true);
    }
    for(const z of [-.08,-.47])board(sides,[.9,-.034,z],[1.55,.069,.042],.27,.55,[0,.22,z>-.2?.75:-.37],[.2,.08,0]);
    for(const x of [.15,1.65])board(oak,[x,-.032,-.274],[.044,.064,.412],.34,.44,[x<1?-.43:.49,.14,0]);
    board(oak,[.9,.014,-.273],[1.8,.028,.546],.46,.55,[-.18,.33,.34],[.15,-.1,.012]);
    board(sides,[.9,.193,-.531],[1.748,.33,.023],.64,.58,[.32,.4,-.16],[0,-.15,0]);
    for(const x of [.015,.60,1.20,1.785]){
      const side=x<.9?-1:1;
      for(const z of [-.1,-.44]){
        const pegGroup=group([x,.045,z]);
        mesh(peg,pin,[0,0,0],[1,1,1],pegGroup);
        move(pegGroup,.62+x*.04,.43,[side*.17,.38,.24],[.6,.3,0]);
      }
      board(sides,[x,.198,-.277],[.03,.34,.538],.78+x*.057,.59,[side*.44,.21,.16],[.02,side*.45,0],.07);
      // Slotted heads stay visible as the shanks turn into the panels.
      for(const z of [-.074,-.44]){
        const bolt=group([x,.361,z]);
        mesh(shaft,iron,[0,-.066,0],[1,1,1],bolt);
        mesh(cap,iron,[0,0,0],[1,1,1],bolt);
        box(dark,[0,.008,0],[.032,.002,.005],bolt);
        move(bolt,1.03+x*.045,.57,[0,.36,.12],[.18,Math.PI*6,0]);
      }
    }
    board(oak,[.9,.382,-.273],[1.8,.028,.546],1.29,.54,[.14,.305,.25],[.08,-.08,.02]);
    for(let j=0;j<3;j++){
      const hinge=group([.031+j*.584,.198,-.018]);
      box(doors,[.285,0,.006],[.569,.33,.022],hinge);
      for(const y of [-.102,.102])box(iron,[.033,y,-.012],[.055,.026,.02],hinge);
      // Set the hinge, then rotate about that exact edge.
      move(hinge,1.34+j*.085,.39,[-.27,-.07,.55],[0,0,0],.06);
      moves.push(t=>{hinge.rotation.y=-1.16*(1-settle(clamp((t-1.68-j*.09)/.51)));});
    }
    function draw(t){
      for(const fn of moves)fn(t);
      renderer.render(scene,camera);
    }
    function release(){
      scene.traverse(obj=>{obj.geometry?.dispose();obj.material?.dispose();});
      maps.forEach(map=>map.dispose());renderer.dispose();
    }
    return {draw,release,ready:renderer.compileAsync?.(scene,camera)};
  }
  async function play(initial){
    if(waiting||disposed||still())return;
    if(!initial) stop();
    clearTimeout(disposeTimer);before(false);
    waiting=true;replay.disabled=true;
    const boot=performance.now();
    const limit=initial?9000:boot+6000;
    let expired=false;
    const timeout=setTimeout(()=>{expired=true;stop();},Math.max(0,limit-boot));
    try{
      if(!film){
        const gl=canvas.getContext('webgl2',{alpha:true,antialias:true,powerPreference:'low-power',failIfMajorPerformanceCaveat:true});
        if(!gl)throw Error('WebGL unavailable');
        // A software renderer draws this scene at a few frames a second and freezes the page while it tries:
        // the photo stays, and Replay still starts the scene for whoever asks.
        if(initial){
          const info=gl.getExtension('WEBGL_debug_renderer_info');
          const name=info?String(gl.getParameter(info.UNMASKED_RENDERER_WEBGL)):'';
          if(/swiftshader|llvmpipe|softpipe|software|basic render/i.test(name)){stop();replay.hidden=false;return;}
        }
        const [T]=await Promise.all([loadThree(),clean.decode(),poster.decode()]);
        if(expired)return;
        film=build(T,gl);
        await film.ready;
      }
      if(expired||performance.now()>limit||still()||disposed||document.hidden||stage.classList.contains('v2-before')){stop();return;}
      clearTimeout(timeout);
      film.draw(0);
      replay.hidden=false;
      if(initial&&stage.getBoundingClientRect().bottom<60){stop();return;}
      stage.classList.add('v2-playing');stage.classList.remove('v2-armed');
      const start=performance.now();
      // The whole assembly takes about five seconds, on load and on replay alike.
      const speed=.48;
      let last=start,stalls=0;
      function tick(now){
        if(now-last>112)stalls++;
        last=now;
        const t=(now-start)*speed/1000;
        if((initial&&stalls>12)||t>2.4||document.hidden||still()){stop();return;}
        try{film.draw(t);raf=requestAnimationFrame(tick);}catch{stop();replay.hidden=true;}
      }
      raf=requestAnimationFrame(tick);
    }catch{stop();replay.hidden=true;}finally{clearTimeout(timeout);waiting=false;replay.disabled=false;}
  }
  replay.addEventListener('click',()=>{asked=true;play(false);});
  const constrained = network?.saveData || ['2g','slow-2g'].includes(network?.effectiveType)
      || navigator.hardwareConcurrency<=2 || navigator.deviceMemory<=2;
  if(!motionOff.matches&&!constrained){
    // The scene waits for the page itself: first the photo, the text and the buttons, then, in a quiet moment, the 3D.
    const begin=()=>{
      if(!stage.classList.contains('v2-before')&&performance.now()<9000) play(true);else stop();
    };
    const quiet=()=>('requestIdleCallback' in window?requestIdleCallback(begin,{timeout:1200}):setTimeout(begin,200));
    if(document.readyState==='complete')quiet();else addEventListener('load',quiet,{once:true});
  } else { stop(); if(motionOff.matches) replay.hidden=false; }
}

function gallerySources(){return {"nursery.jpg":"data:image/avif;base64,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","movie-night.jpg":"data:image/avif;base64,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","rental.jpg":"data:image/avif;base64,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","room-before.jpg":"data:image/avif;base64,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","level.jpg":"data:image/avif;base64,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"}}

/* Embedded fallback for a three-file preview. Three.js r170, ESM, gzip.
The MIT License

Copyright © 2010-2024 three.js authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
*/
function packedThree(){return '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'}
})();
