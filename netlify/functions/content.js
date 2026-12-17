// Entrega el contenido de los Niveles II y III desde Supabase (vía REST).
// El contenido (propiedad intelectual) vive SOLO en la base de datos protegida,
// NUNCA en el repositorio público. La service_role key vive SOLO en Netlify env:
//   SUPABASE_URL          -> https://xxxxx.supabase.co
//   SUPABASE_SERVICE_KEY  -> service_role key (secreta)
//
// Desbloqueo:
//   - Nivel II se abre solo al terminar el Nivel I (las 35 lecciones hechas).
//   - Nivel III se abre solo al terminar el Nivel II.
//   - El panel Admin puede forzar bloqueo/desbloqueo por alumno
//     (tabla student_entitlements). Si existe fila, ESA manda.

const LEVEL1_LESSONS = 35; // Nivel I: lecciones l1..l35 en student_progress.done

exports.handler = async (event) => {
  const headers = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Content-Type': 'application/json'
  };
  if (event.httpMethod === 'OPTIONS') return { statusCode: 200, headers, body: '' };

  const URL = process.env.SUPABASE_URL;
  const KEY = process.env.SUPABASE_SERVICE_KEY;

  // Diagnóstico sin exponer secretos: GET /.netlify/functions/content
  if (event.httpMethod === 'GET') {
    return { statusCode: 200, headers, body: JSON.stringify({ hasUrl: !!URL, hasKey: !!KEY }, null, 2) };
  }
  if (!URL || !KEY) {
    return { statusCode: 200, headers, body: JSON.stringify({ error: 'Supabase no configurado' }) };
  }

  const BASE = URL.replace(/\/+$/, '').replace(/\/rest\/v1$/, '');
  const sb = (path, opts = {}) => fetch(`${BASE}/rest/v1/${path}`, {
    ...opts,
    headers: {
      'apikey': KEY,
      'Authorization': `Bearer ${KEY}`,
      'Content-Type': 'application/json',
      ...(opts.headers || {})
    }
  });

  // ¿Completó el alumno todas las lecciones de un nivel? (según done jsonb)
  const levelDoneCount = (done, level) => {
    let n = 0;
    if (level === 1) {
      for (let i = 1; i <= LEVEL1_LESSONS; i++) if (done['l' + i]) n++;
      return n;
    }
    // Niveles II/III: claves tipo l2_1, l3_1 ...
    const re = new RegExp('^l' + level + '_(\\d+)$');
    for (const k in done) if (re.test(k) && done[k]) n++;
    return n;
  };

  try {
    const body = JSON.parse(event.body || '{}');
    const action = body.action || 'status';
    const studentId = body.studentId;

    if (!studentId || !/^[A-Za-z0-9]{2,8}$/.test(studentId)) {
      return { statusCode: 400, headers, body: JSON.stringify({ error: 'studentId inválido' }) };
    }
    const sid = studentId.toUpperCase();
    const isAdmin = (sid === 'ADMI');

    // Avance del alumno (para auto-desbloqueo)
    const pr = await sb(`student_progress?student_id=eq.${encodeURIComponent(sid)}&select=done`);
    const prRows = await pr.json().catch(() => []);
    const done = (Array.isArray(prRows) && prRows[0] && prRows[0].done) ? prRows[0].done : {};

    // Overrides de admin por alumno
    const en = await sb(`student_entitlements?student_id=eq.${encodeURIComponent(sid)}&select=level,unlocked`);
    const enRows = await en.json().catch(() => []);
    const override = {};
    if (Array.isArray(enRows)) enRows.forEach(r => { override[r.level] = r.unlocked; });

    // Cuántas lecciones publicadas tiene cada nivel (para saber si está "completo")
    const cc = await sb(`course_content?published=eq.true&select=level,lesson_no`);
    const ccRows = await cc.json().catch(() => []);
    const published = { 2: [], 3: [] };
    if (Array.isArray(ccRows)) ccRows.forEach(r => { if (published[r.level]) published[r.level].push(r.lesson_no); });
    published[2].sort((a, b) => a - b); published[3].sort((a, b) => a - b);

    // Regla de desbloqueo por nivel
    const unlocked = (level) => {
      if (isAdmin) return true;
      if (level in override) return !!override[level]; // admin manda
      if (level === 2) return levelDoneCount(done, 1) >= LEVEL1_LESSONS;
      if (level === 3) {
        const n2 = published[2].length;
        return n2 > 0 && levelDoneCount(done, 2) >= n2;
      }
      return false;
    };

    // ── estado de niveles (para la pantalla de inicio) ──
    if (action === 'status') {
      return { statusCode: 200, headers, body: JSON.stringify({
        levels: {
          2: { unlocked: unlocked(2), lessons: published[2].length, source: (2 in override ? 'admin' : 'auto') },
          3: { unlocked: unlocked(3), lessons: published[3].length, source: (3 in override ? 'admin' : 'auto') }
        },
        level1Done: levelDoneCount(done, 1),
        level1Total: LEVEL1_LESSONS
      }) };
    }

    // ── lista de lecciones de un nivel ──
    if (action === 'list') {
      const level = Number(body.level);
      if (![2, 3].includes(level)) return { statusCode: 400, headers, body: JSON.stringify({ error: 'nivel inválido' }) };
      if (!unlocked(level)) return { statusCode: 200, headers, body: JSON.stringify({ locked: true, level }) };
      const r = await sb(`course_content?level=eq.${level}&published=eq.true&select=lesson_no,title,topic&order=lesson_no.asc`);
      const rows = await r.json().catch(() => []);
      const list = (Array.isArray(rows) ? rows : []).map(x => ({
        lesson_no: x.lesson_no, title: x.title, topic: x.topic,
        done: !!done['l' + level + '_' + x.lesson_no]
      }));
      return { statusCode: 200, headers, body: JSON.stringify({ level, lessons: list }) };
    }

    // ── una lección completa (gated) ──
    if (action === 'lesson') {
      const level = Number(body.level);
      const lessonNo = Number(body.lesson_no);
      if (![2, 3].includes(level) || !Number.isInteger(lessonNo)) {
        return { statusCode: 400, headers, body: JSON.stringify({ error: 'parámetros inválidos' }) };
      }
      if (!unlocked(level)) return { statusCode: 200, headers, body: JSON.stringify({ locked: true, level }) };
      const r = await sb(`course_content?level=eq.${level}&lesson_no=eq.${lessonNo}&published=eq.true&select=level,lesson_no,title,topic,parts`);
      const rows = await r.json().catch(() => []);
      if (!Array.isArray(rows) || !rows[0]) return { statusCode: 200, headers, body: JSON.stringify({ error: 'lección no encontrada' }) };
      return { statusCode: 200, headers, body: JSON.stringify(rows[0]) };
    }

    return { statusCode: 400, headers, body: JSON.stringify({ error: 'action inválida' }) };
  } catch (e) {
    return { statusCode: 200, headers, body: JSON.stringify({ error: e.message }) };
  }
};
