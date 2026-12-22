# -*- coding: utf-8 -*-
"""v0.45 서비스 워커: 바탕 조각의 묶음이 바뀌면(이름의 지문이 다르면) 받아 둔 옛 묶음을 치운다"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _p import F
s = F('pwa/sw.js')
s.rep("function tile(req) { ", """var tileSet = '';
function tileTidy(c, url) {                                  // v0.45: 지도가 바뀌면 옛 조각(다른 지문의 폴더)은 다시 쓰이지 않는다 — 한 번만 치운다
  var m = /\\/tiles\\/(t4-[0-9a-f]+)\\//.exec(url); if (!m || tileSet === m[1]) return; tileSet = m[1];
  c.keys().then(function (ks) { ks.forEach(function (k) { if (k.url.indexOf('/tiles/' + tileSet + '/') < 0) c.delete(k); }); });
}
function tile(req) { """)
s.rep("      return fetch(req).then(function (r) { if (r && r.ok) c.put(req, r.clone()); return r; });\n    });\n  });\n}\nself.addEventListener('fetch'", "      return fetch(req).then(function (r) { if (r && r.ok) { c.put(req, r.clone()); tileTidy(c, req.url); } return r; });\n    });\n  });\n}\nself.addEventListener('fetch'")
s.save(); print('s6 ok')
