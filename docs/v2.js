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
    "Минимум за выезд $129, с мебелью $149",
    "Мінімум за виїзд $129, з меблями $149",
    "Mínimo por visita $129, con muebles $149"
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
    "от $69",
    "від $69",
    "desde $69"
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
    "До 55″ на ваш кронштейн, на деревянный каркас. Спрячем провода за $59, короб покупаете вы.",
    "До 55″ на ваш кронштейн, на дерев’яний каркас. Сховаємо дроти за $59, короб купуєте ви.",
    "Hasta 55″ con tu soporte sobre montantes de madera. Ocultamos los cables por $59; usted compra la canaleta."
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
    "Заедает дверь, разболталась петля или шатается полка? Первая мелкая работа стоит $79, каждая следующая $39.",
    "Заїдають двері, розхиталася петля чи полиця? Перша дрібна робота коштує $79, кожна наступна $39.",
    "Una puerta atascada, una bisagra floja o un estante inestable. El primer arreglo cuesta $79 y cada uno adicional $39."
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
    "от $295",
    "від $295",
    "desde $295"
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
    "по $395 за каждого",
    "по $395 за кожного",
    "$395 por cada uno"
  ],
  "setup.day": [
    "Целый день вдвоём, до 8 часов",
    "Цілий день удвох, до 8 годин",
    "Día completo, los dos, hasta 8 horas"
  ],
  "setup.dayEach": [
    "по $745 за каждого",
    "по $745 за кожного",
    "$745 por cada uno"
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
    "от $149",
    "від $149",
    "desde $149"
  ],
  "from.A5c": [
    "от $69",
    "від $69",
    "desde $69"
  ],
  "from.A3n": [
    "от $69",
    "від $69",
    "desde $69"
  ],
  "from.A3": [
    "от $169",
    "від $169",
    "desde $169"
  ],
  "from.A5": [
    "от $129",
    "від $129",
    "desde $129"
  ],
  "from.A5b": [
    "от $129",
    "від $129",
    "desde $129"
  ],
  "from.A5v": [
    "от $399",
    "від $399",
    "desde $399"
  ],
  "from.A6": [
    "от $139",
    "від $139",
    "desde $139"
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
    "Второй такой же ТВ · скидка $20",
    "Другий такий самий ТВ · знижка $20",
    "Segundo TV igual · $20 menos"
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
    "Подготовка к сезону или отъезду, от $295",
    "Підготовка до сезону або від’їзду, від $295",
    "Apertura o cierre de temporada, desde $295"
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
    "На бетоне или металлическом каркасе монтаж стоит на $50 больше за каждый ТВ.",
    "На бетоні або металевому каркасі монтаж коштує на $50 більше за кожен ТВ.",
    "El hormigón y los montantes metálicos suman $50 por TV."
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
    "Montaje de TV y pared"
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

function packedThree(){return ''}
})();
