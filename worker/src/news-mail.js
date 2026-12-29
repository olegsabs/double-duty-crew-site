// The confirmation letter in four languages. It only asks to confirm: no offers and no prices in it.
const WORDS = {
  en: ['Confirm your email', 'One tap and you are in', 'Someone, hopefully you, asked for letters from Double Duty Crew at this address. Tap the button and the next one will come to you.', 'Yes, send me letters', 'If it was not you, do nothing: without the tap we will not write and will delete this address in 30 days.', 'Delete it now'],
  ru: ['Подтвердите почту', 'Осталось одно нажатие', 'Кто-то, надеемся, что вы, попросил присылать на этот адрес письма Double Duty Crew. Нажмите кнопку, и следующее придёт вам.', 'Да, присылайте', 'Если это были не вы, ничего не делайте: без нажатия мы писать не будем и через 30 дней удалим адрес.', 'Удалить сейчас'],
  uk: ['Підтвердьте пошту', 'Залишилося одне натискання', 'Хтось, сподіваємося, що ви, попросив надсилати на цю адресу листи Double Duty Crew. Натисніть кнопку, і наступний прийде вам.', 'Так, надсилайте', 'Якщо це були не ви, нічого не робіть: без натискання ми не писатимемо й за 30 днів видалимо адресу.', 'Видалити зараз'],
  es: ['Confirme su correo', 'Falta un toque', 'Alguien, esperamos que usted, pidió recibir en esta dirección las cartas de Double Duty Crew. Toque el botón y la próxima le llegará.', 'Sí, quiero recibirlas', 'Si no fue usted, no haga nada: sin el toque no escribiremos y borraremos esta dirección en 30 días.', 'Borrarla ahora'],
};

export function MAIL(lang, yes, stop) {
  const [subject, h, p, go, no, del] = WORDS[lang] || WORDS.en;
  return {
    subject: subject + ' | Double Duty Crew',
    text: `${h}\n\n${p}\n\n${go}: ${yes}\n\n${no}\n${del}: ${stop}\n\nDouble Duty Crew\nhttps://doubledutycrew.com`,
    html: `<!doctype html><html lang="${lang}"><body style="margin:0;background:#f6f2ea;color:#14201f;font:17px/1.55 Arial,sans-serif"><div style="max-width:520px;margin:0 auto;padding:40px 24px">`
      + `<p style="margin:0 0 28px;font-weight:700">Double Duty Crew</p><h1 style="margin:0 0 16px;font-size:30px;line-height:1.15">${h}</h1><p style="margin:0 0 26px">${p}</p>`
      + `<p style="margin:0 0 30px"><a href="${yes}" style="display:inline-block;padding:15px 24px;border-radius:9px;background:#14201f;color:#ffffff;text-decoration:none;font-weight:700">${go}</a></p>`
      + `<p style="margin:0;font-size:14px;color:#465652">${no} <a href="${stop}" style="color:#465652">${del}</a></p></div></body></html>`,
  };
}
