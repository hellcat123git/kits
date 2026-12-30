// Original characters for the test scene: Pip (delivery kid) and Mrs. Oduya (baker).
// character(spec, pose) returns an SVG <g> in a 400x640 box, feet at y=610. Parts carry ids/classes so they can be animated.
(function () {
  const INK = "#2a1b1f";
  const P = (d, fill, sw = 6, extra = "") => `<path d="${d}" fill="${fill}" stroke="${INK}" stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="round" ${extra}/>`;
  const L = (d, sw = 5, col = INK, extra = "") => `<path d="${d}" fill="none" stroke="${col}" stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="round" ${extra}/>`;
  const E = (cx, cy, rx, ry, fill, sw = 6) => `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="${fill}" stroke="${INK}" stroke-width="${sw}"/>`;
  // limb = outlined thick stroke through shoulder, elbow, hand
  const limb = (pts, w, col) => { const d = `M${pts[0]} Q${pts[1]} ${pts[2]}`; return L(d, w + 11) + L(d, w, col); };
  function hand([x, y], kind, ang, skin) {
    let s;
    if (kind === "point") s = P("M-20,-12 Q-24,18 2,22 Q22,20 22,4 L52,0 Q62,-10 50,-15 L20,-14 Q2,-28 -20,-12Z", skin, 5.5) + L("M2,6 Q10,10 18,6 M0,14 Q8,18 15,15", 3.5);
    else if (kind === "open") s = P("M-20,-10 Q-22,20 4,22 L30,20 Q40,13 30,9 Q46,5 36,-3 Q48,-10 34,-14 Q40,-24 24,-22 L8,-18 Q6,-38 -6,-32 Q-10,-20 -20,-10Z", skin, 5.5);
    else s = E(0, 0, 22, 21, skin, 5.5) + L("M-4,-10 Q10,-6 16,-10 M-2,0 Q12,4 19,0 M-4,10 Q8,14 15,11", 3.5);
    return `<g transform="translate(${x},${y}) rotate(${ang || 0})">${s}</g>`;
  }
  const FACES = {
    //       lid  browL(y,tilt)  browR      mouth
    calm:    { lid: 0.18, bl: [0, 0],     br: [0, 0],    m: "smile" },
    happy:   { lid: 0.0,  bl: [-10, -6],  br: [-10, 6],  m: "grin" },
    worried: { lid: 0.1,  bl: [-4, -18],  br: [-4, 18],  m: "wobble" },
    shock:   { lid: 0.0,  bl: [-22, -6],  br: [-22, 6],  m: "o" },
    smug:    { lid: 0.48, bl: [6, 4],     br: [-12, -8], m: "smirk" },
    deadpan: { lid: 0.45, bl: [4, 0],     br: [4, 0],    m: "flat" },
  };
  const MOUTHS = {
    smile: () => L("M180,262 Q203,280 228,260", 6),
    grin: () => P("M172,254 Q203,262 236,250 Q232,296 203,297 Q176,295 172,254Z", "#5b1f27") + P("M178,258 Q203,266 230,255 L228,266 Q203,275 180,268Z", "#fff6e6", 3) + `<path d="M188,288 Q204,276 222,288 Q212,295 203,295 Q194,295 188,288Z" fill="#e0707a"/>`,
    wobble: () => L("M178,272 Q190,260 202,270 T228,266", 6),
    o: () => E(204, 272, 17, 23, "#5b1f27"),
    smirk: () => L("M182,270 Q208,278 232,254 M228,250 Q236,254 236,262", 6),
    flat: () => L("M182,268 L226,266", 6),
  };
  function eyes(f, look, id, skin) {
    const [lx, ly] = look || [0, 0];
    return [[166, 185, 27, 31, "l"], [236, 183, 29, 33, "r"]].map(([x, y, rx, ry, k]) => {
      const clip = `${id}-eye-${k}`;
      const lidY = y - ry + 2 * ry * f.lid;
      return `<clipPath id="${clip}"><ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}"/></clipPath>` + E(x, y, rx, ry, "#fffaf0", 0) +
        `<g class="pupil">` + `<circle cx="${x + 3 + lx}" cy="${y + 3 + ly}" r="12" fill="${INK}"/><circle cx="${x + 7 + lx}" cy="${y - 2 + ly}" r="4" fill="#fff"/></g>` +
        (f.lid > 0.02 ? `<g clip-path="url(#${clip})"><rect x="${x - 40}" y="${y - 60}" width="80" height="${lidY - y + 60}" fill="${skin}"/>` + L(`M${x - 40},${lidY} L${x + 40},${lidY}`, 6) + `</g>` : "") +
        `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="none" stroke="${INK}" stroke-width="6"/>`;
    }).join("");
  }
  const brow = (x, y, tilt, col) => `<g transform="translate(${x},${y}) rotate(${tilt})">${P("M-28,4 Q0,-12 28,2 Q30,11 22,11 Q0,1 -24,13 Q-32,12 -28,4Z", col, 3)}</g>`;

  const CAST = {
    pip: { skin: "#f0b98a", skinD: "#d9925f", hair: "#3b2a55", top: "#e9a93a", topD: "#c4832a", legs: "#2f6d73", shoes: "#8a3b32" },
    oduya: { skin: "#96583a", skinD: "#77402a", hair: "#e9e4ee", top: "#7b3f6b", topD: "#5f2f53", legs: "#3d3552", shoes: "#2a1b1f" },
  };

  function character(who, pose = {}) {
    const c = CAST[who], f = FACES[pose.face || "calm"], id = pose.id || who;
    const armL = pose.armL || [[140, 345], [102, 405], [112, 468]], armR = pose.armR || [[262, 345], [300, 405], [290, 468]];
    const baker = who === "oduya";
    let s = `<g id="${id}" class="char">`;
    s += `<ellipse cx="203" cy="616" rx="112" ry="13" fill="#000" opacity=".18"/>`;
    // legs and shoes
    if (!baker) s += limb([[172, 460], [168, 520], [166, 578]], 34, c.legs) + limb([[232, 460], [238, 520], [242, 578]], 34, c.legs);
    s += P("M140,576 Q178,562 192,588 L192,606 L126,606 Q122,586 140,576Z", c.shoes) + P("M222,576 Q260,564 280,590 Q286,606 270,607 L218,606 L218,588Z", c.shoes);
    const left = limb(armL, 36, c.top) + hand(armL[2], pose.handL || "fist", pose.angL ?? 100, c.skin);
    if (!pose.frontL) s += left; // frontL: the left arm crosses in front of the body
    // torso
    if (baker) {
      s += P("M150,318 Q203,300 256,318 Q290,430 304,570 Q203,596 100,570 Q116,430 150,318Z", c.top);
      s += P("M164,372 L242,372 L266,550 Q203,568 140,550Z", "#f6efe0") + L("M164,372 L158,322 M242,372 L248,322", 8, "#f6efe0") + P("M174,462 L232,462 L230,506 Q203,516 176,506Z", "#e8dcc4", 4);
    } else {
      s += P("M148,318 Q203,300 260,318 Q278,400 272,474 Q203,492 136,474 Q130,400 148,318Z", c.top);
      s += `<path d="M240,322 Q266,400 262,472 Q248,478 236,479 Q250,400 240,322Z" fill="${c.topD}"/>`;
      s += L("M203,330 L203,478", 4) + `<circle cx="217" cy="372" r="8" fill="${c.topD}" stroke="${INK}" stroke-width="4"/><circle cx="217" cy="420" r="8" fill="${c.topD}" stroke="${INK}" stroke-width="4"/>`;
      s += P("M150,316 Q200,348 258,316 L266,340 Q232,356 214,344 L226,408 L196,388 L186,348 Q160,352 142,336Z", "#c8473f", 5); // scarf
      s += P("M142,318 L250,452 L232,466 L134,340Z", "#7a5232", 4) + P("M214,424 L282,420 L286,484 L220,490Z", "#9a6a41", 5) + L("M216,446 L282,440", 4); // satchel
    }
    // head
    s += `<g class="head">`;
    if (baker) s += E(203, 88, 62, 52, c.hair) + L("M165,75 q18,-22 40,-8 M205,55 q26,-2 34,22", 4, "#bdb3c8");
    s += E(94, 208, 24, 29, c.skin) + L("M88,200 q14,4 8,22", 4) + E(312, 206, 24, 29, c.skin) + L("M318,198 q-14,4 -8,22", 4);
    const head = baker ? "M102,180 Q104,96 203,94 Q304,96 304,184 Q306,300 203,312 Q100,300 102,180Z" : "M100,178 Q104,92 205,92 Q308,96 304,190 Q300,266 262,296 Q203,326 144,296 Q102,262 100,178Z";
    s += P(head, c.skin);
    s += `<path d="M270,116 Q302,150 302,196 Q298,264 262,294 Q236,310 210,311 Q266,270 272,206 Q278,160 270,116Z" fill="${c.skinD}" opacity=".75"/>`;
    s += `<ellipse cx="130" cy="238" rx="19" ry="11" fill="#d8605a" opacity=".45"/><ellipse cx="270" cy="236" rx="19" ry="11" fill="#d8605a" opacity=".45"/>`;
    s += eyes(f, pose.look, id, c.skin);
    s += brow(162, (baker ? 138 : 145) + f.bl[0], f.bl[1], baker ? "#cfc7d6" : c.hair) + brow(240, (baker ? 135 : 142) + f.br[0], f.br[1], baker ? "#cfc7d6" : c.hair);
    if (baker) {
      s += `<g fill="none" stroke="#c99a3e" stroke-width="6"><circle cx="166" cy="190" r="38"/><circle cx="238" cy="188" r="39"/><path d="M204,186 q0,-8 -2,0"/><path d="M128,186 L104,196 M277,184 L304,194"/></g>`;
      s += P("M192,214 Q214,206 224,232 Q230,250 204,249 Q184,249 184,236 Q186,220 192,214Z", c.skinD, 5);
    } else {
      s += P("M196,196 Q206,200 222,228 Q232,248 208,248 Q190,248 188,238", c.skinD, 5.5);
      s += [[132,226],[144,220],[146,233],[262,222],[274,228],[260,233]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="3" fill="#a8613d"/>`).join("");
    }
    s += `<g class="mouth">${MOUTHS[pose.mouth || f.m]()}</g>`;
    if (baker) s += P("M100,190 Q92,96 176,88 Q203,76 232,88 Q314,98 306,192 Q290,128 240,128 Q214,144 172,128 Q116,128 100,190Z", c.hair);
    else {
      s += P("M98,178 Q76,150 100,132 L84,112 Q110,108 116,116 Q122,84 154,86 L154,70 Q182,70 190,82 L300,120 Q322,150 308,196 Q292,150 262,132 Q200,150 150,128 Q112,140 98,178Z", c.hair);
      s += `<g class="cap" transform="translate(0,-16)">`;
      s += P("M104,122 Q112,44 208,42 Q298,46 308,118 Q210,88 104,122Z", "#2f6d73") + P("M104,122 Q206,90 308,118 L312,136 Q208,108 102,140Z", "#24565b") +
        P("M250,112 Q328,104 362,140 Q316,140 262,130Z", "#24565b") + E(206, 42, 13, 9, "#24565b", 5) + L("M150,62 Q146,86 148,106 M262,62 Q270,84 270,106", 3.5, "#24565b") + `</g>`;
    }
    s += `</g>`;
    if (pose.frontL) s += left;
    s += limb(armR, 36, c.top) + hand(armR[2], pose.handR || "fist", pose.angR ?? 80, c.skin);
    if (pose.penny) s += `<g transform="translate(${armR[2][0] + pose.penny[0]},${armR[2][1] + pose.penny[1]})">${E(0, 0, 24, 24, "#c9743a", 5)}<circle r="15" fill="none" stroke="#8d4a22" stroke-width="4"/><path d="M-5,-4 L2,-9 L2,9" stroke="#8d4a22" stroke-width="4" fill="none"/></g>`;
    return s + `</g>`;
  }
  window.character = character;
})();
