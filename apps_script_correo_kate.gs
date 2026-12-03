/**
 * Aviso por correo a Kate cuando alguien entrega su ejercicio del Design Onboarding.
 *
 * Dónde va: en el Google Sheet del cuestionario → Extensiones → Apps Script.
 * Cómo funciona: cada 5 minutos revisa la pestaña "Ejercicios"; a cada fila nueva
 * (con liga y sin "Correo a Kate") envía el aviso y marca la fila como enviada.
 * Kate deja sus comentarios directo en la slide de cada persona.
 */

// Quiénes reciben el aviso (separados por coma)
const CORREOS_AVISO = 'kate.ayala@npna.com';
const PESTANA = 'Ejercicios';
const LIGA_RESULTADO = 'https://docs.google.com/presentation/d/13PuzfGNslpsYCvYKeOQxGoMbtP3HH4qF5IdtslZmtJ0/edit?usp=sharing';

function enviarEjerciciosNuevos() {
  const libro = SpreadsheetApp.getActiveSpreadsheet();
  const hoja = libro.getSheetByName(PESTANA);
  if (!hoja || hoja.getLastRow() < 2) return;

  const datos = hoja.getDataRange().getValues();
  const enc = datos[0];
  const col = (nombre) => enc.indexOf(nombre);
  const cEstado = col('Correo a Kate');

  for (let i = 1; i < datos.length; i++) {
    const fila = datos[i];
    const liga = fila[col('Liga del ejercicio')];
    if (!liga || fila[cEstado]) continue;   // sin liga o ya enviado

    const nombre = fila[col('Usuario')];
    const correo = fila[col('Correo')];
    const calif = fila[col('Calificación del quiz')];

    const html =
      '<p>¡Hola, Kate!</p>' +
      '<p><b>' + nombre + '</b> (' + correo + ') entregó su ejercicio del Design Onboarding.</p>' +
      '<ul>' +
      '<li><b>Ejercicio:</b> <a href="' + liga + '">abrir en Google Slides</a></li>' +
      '<li><b>Calificación del cuestionario:</b> ' + calif + '</li>' +
      '<li><b>Resultado de referencia:</b> <a href="' + LIGA_RESULTADO + '">ver ejemplo</a></li>' +
      '</ul>' +
      '<p>Puedes dejarle tus comentarios directo en su slide. Si lo mencionas con @ en el comentario, ' +
      'le llegará una notificación. Todas las entregas quedan registradas en la pestaña ' +
      '<a href="' + libro.getUrl() + '">Ejercicios</a> del Sheet.</p>' +
      '<p>¡Gracias!</p>';

    MailApp.sendEmail({
      to: CORREOS_AVISO,
      subject: 'Design Onboarding · Ejercicio de ' + nombre + ' para revisar',
      htmlBody: html,
      replyTo: correo,
    });
    hoja.getRange(i + 1, cEstado + 1)
        .setValue('Enviado ' + Utilities.formatDate(new Date(), 'America/Mexico_City', 'yyyy-MM-dd HH:mm'));
  }
}

/** Ejecuta esta función UNA sola vez para que el aviso corra solo cada 5 minutos. */
function activarAvisoAutomatico() {
  ScriptApp.getProjectTriggers().forEach((t) => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('enviarEjerciciosNuevos').timeBased().everyMinutes(5).create();
}

/** Prueba: envía un correo de ejemplo ahora mismo a CORREOS_AVISO para confirmar que llegan. */
function probarCorreo() {
  MailApp.sendEmail({
    to: CORREOS_AVISO,
    subject: 'Design Onboarding · Prueba del aviso de ejercicios',
    htmlBody: '<p>¡Hola! Este es un correo de prueba del aviso de ejercicios del Design Onboarding. ' +
              'Si lo recibes, el envío funciona correctamente.</p>',
    replyTo: 'arlen.martinez@npna.com',
  });
}
