  const el = id => document.getElementById(id);
  const scene = el("scene"), entry = el("entry"), feedback = el("feedback");
  let current;

  const colours = { B:"#82abff", Y:"#ffda65", M:"#64e0bd", R:"#ff907b", ".":"#324563" };
  const names = { B:"blue", Y:"yellow", M:"mint", R:"coral", ".":"empty" };
  function projections({views}) {
    scene.className = "views";
    for (const [title,rows] of Object.entries(views)) {
      const figure = document.createElement("figure");
      const description = rows.map(row => [...row].map(c => names[c]).join(", ")).join("; ");
      const cells = rows.map((row,y) => [...row].map((c,x) =>
        `<rect x="${30*x}" y="${30*y}" width="28" height="28" rx="3" fill="${colours[c]}"/>`
      ).join("")).join("");
      const edge = title === "Top" ? '<path d="M0 63H88" stroke="#172643" stroke-width="4"/>' : "";
      const left = -4 - (3-rows[0].length)*15;
      figure.innerHTML = `<svg role="img" aria-label="${description}" viewBox="${left} -5 96 ${rows.length*30+10}">${cells}${edge}</svg><figcaption>${title}</figcaption>`;
      scene.append(figure);
    }
  }

  function drawModels(reverse) {
    const {paint,models,views} = current.visual;
    const top = 22*views.Front.length;
    models.forEach((model,i) => {
      let drawing = '<path d="M48 0l72 36-48 24-72-36Z" fill="#d6ddf0" stroke="#acb9d3"/>';
      if (reverse) drawing += '<path d="M48 0l72 36" stroke="#172643" stroke-width="4"/>';
      for (let y=0; y<2; y++) for (let x=0; x<3; x++) {
        const row = reverse ? 1-y : y, col = reverse ? 2-x : x;
        for (let z=1; z<=model[row][col]; z++) {
          drawing += `<g transform="translate(${48+24*(x-y)} ${12*(x+y)-22*z})"
              fill="${colours[paint[row][col]]}" stroke="#172643" stroke-linejoin="round">
            <path d="M0 0l24 12-24 12-24-12Z"/>
            <path d="M-24 12l24 12v22l-24-12Z"/>
            <path d="M24 12L0 24v22l24-12Z"/>
            <path d="M24 12L0 24v22l24-12Z" fill="#172643" opacity=".23"/></g>`;
        }
      }
      const button = el("choices").children[i];
      const rows = model.map((row,y) => row.map((h,x) => h ? `${h} ${names[paint[y][x]]}` : "empty").join(", "));
      button.setAttribute("aria-label", `${current.options[i]}. Back row: ${rows[0]}. Front row: ${rows[1]}.`);
      if (!reverse) drawing += '<path d="M0 24l72 36" stroke="#172643" stroke-width="4"/>';
      button.innerHTML = `<svg aria-hidden="true" viewBox="-5 ${-top-5} 130 ${top+70}">${drawing}</svg>${current.options[i]}`;
    });
    el("rotate").textContent = reverse ? "View models from the front" : "View models from behind";
    el("rotate").onclick = () => drawModels(!reverse);
  }

  function colourCards(node) {
    if (current.category !== "Card games" || !/[♥♦]/.test(node.textContent)) return;
    const parts = node.textContent.split(/(\d*[♥♦])/);
    node.replaceChildren(...parts.map((text,i) => {
      if (i % 2 === 0) return text;
      const red = document.createElement("b");
      red.className = "red-suit";
      red.textContent = text;
      return red;
    }));
  }

  function drawWindows(grids) {
    scene.className = "windows";
    for (const [rows,cols] of grids) {
      const figure = document.createElement("figure");
      figure.style.width = `${cols*28+4}px`;
      const panes = document.createElement("div");
      panes.className = "panes";
      panes.style.gridTemplateColumns = `repeat(${cols}, 1fr)`;
      for (let i=0; i<rows*cols; i++) panes.append(document.createElement("div"));
      const caption = document.createElement("figcaption");
      caption.textContent = `${rows} rows × ${cols} columns`;
      figure.append(panes, caption);
      scene.append(figure);
    }
  }

  function drawTanks(reveal = false) {
    const choices = el("choices");
    choices.classList.toggle("revealed", reveal);
    function tap(x, rate, blocked = false) {
      return `<g transform="translate(${x},0)">
        <text y="17" font-size="13">${rate} L/min</text>
        <path d="M-22 35H0V43" fill="none" stroke="#486782" stroke-width="9"/>
        <path d="M-18 25H-6M-12 25V33" stroke="#1370be" stroke-width="4"/>
        ${blocked ? '<path d="M-24 23L6 49M6 23L-24 49" stroke="#c82138" stroke-width="5"/>'
          : '<path d="M0 49Q-9 61 0 62Q9 61 0 49" fill="#0284c7"/>'}
      </g>`;
    }
    current.visual.forEach(({capacity,inlet,extra,blocked,drain}, i) => {
      const button = choices.children[i];
      const rate = inlet + (blocked ? 0 : extra) - drain;
      const minutes = capacity / rate;
      const result = reveal ? `${rate} L/min net · ${minutes} min` : "";
      button.classList.toggle("solution", reveal && String(i+1) === current.answer);
      button.setAttribute("aria-label", `Tank ${i+1}, ${capacity} litres, ${inlet} litres per minute in`
        + (extra ? `, second tap ${extra} litres per minute ${blocked ? "blocked" : "open"}` : "")
        + (drain ? `, ${drain} litres per minute out` : "") + ` ${result}`);
      button.innerHTML = `Tank ${i+1}
        <svg aria-hidden="true" viewBox="0 0 140 ${drain ? 203 : 165}" text-anchor="middle" fill="#172643">
          ${tap(extra ? 35 : 70,inlet)}${extra ? tap(105,extra,blocked) : ""}
          <rect class="water" style="--duration:${minutes*0.35}s" x="18" y="70" width="104" height="80" fill="#65cefa"/>
          <path d="M18 66V150H122V66" stroke="#254666" stroke-width="4" fill="none"/>
          <path d="M20 86h10M20 110h10M20 134h10" stroke="#486782" stroke-width="2"/>
          <text x="70" y="118" font-size="22">${capacity} L</text>
          ${drain ? `<path d="M70 150v22m-7-7 7 7 7-7" stroke="#a63614" stroke-width="4" fill="none"/>
            <text x="70" y="193" fill="#a63614" font-size="15">Out: ${drain} L/min</text>` : ""}
        </svg>${result}`;
    });
  }

  function drawSudoku(grid, answer = "") {
    const table = document.createElement("table");
    table.className = "sudoku";
    table.setAttribute("aria-label", "Mini Sudoku");
    const body = table.createTBody();
    let index = 0;
    for (const digits of grid) {
      const row = body.insertRow();
      for (const digit of digits) {
        const cell = row.insertCell();
        if (digit === ".") {
          cell.className = answer ? "solved" : "missing";
          cell.textContent = answer[index++] || "?";
        } else cell.textContent = digit;
      }
    }
    scene.replaceChildren(table);
  }

  function drawStalls(menu) {
    scene.className = "stalls";
    const table = document.createElement("table");
    table.setAttribute("aria-label", "Food stalls");
    const header = table.createTHead().insertRow();
    for (const title of ["Stall", "Price", "Food type", "Status"]) {
      const cell = document.createElement("th");
      cell.scope = "col";
      cell.textContent = title;
      header.append(cell);
    }
    const body = table.createTBody();
    menu.forEach(([price,food,status],i) => {
      const row = body.insertRow();
      const number = document.createElement("th");
      number.scope = "row";
      number.textContent = i+1;
      row.append(number);
      row.insertCell().textContent = `₹${price}`;
      row.insertCell().textContent = food === "veg" ? "Vegetarian" : "Non-vegetarian";
      row.insertCell().textContent = status === "open" ? "Open" : "Closed";
    });
    scene.append(table);
  }

  // Same a-g order as the generator: top, upper pair, middle, lower pair, bottom.
  const segments = ["abcefg","cf","acdeg","acdfg","bcdf","abdfg","abdefg","acf","abcdefg","abcdfg"];
  const positions = [["top",50,15],["upper left",15,50],["upper right",85,50],
    ["middle",50,85],["lower left",15,120],["lower right",85,120],["bottom",50,155]];

  function drawMatches(start, solution) {
    scene.className = "matches";
    const board = document.createElement("div");
    board.className = "match-board";
    board.style.setProperty("--digits",start.length);
    const hint = document.createElement("div");
    hint.setAttribute("role","status");
    hint.textContent = solution ? "Coral marks the original position. Green marks the new one."
      : "Tap a match, then a dashed space, or type your answer below.";
    scene.replaceChildren(board,hint);
    let selected;

    function choose(slot) {
      if (!slot.classList.contains("empty")) {
        selected?.classList.remove("highlight");
        selected = slot;
        slot.classList.add("highlight");
        hint.textContent = "Tap a dashed space to place the match.";
        return;
      }
      if (!selected) {
        hint.textContent = "Select a match first.";
        return;
      }
      const result = [...board.children].map(digit => {
        const mask = [...digit.children].filter(s => s === slot || (s !== selected && !s.classList.contains("empty")))
          .map(s => s.dataset.segment).join("");
        return segments.indexOf(mask);
      });
      if (result.includes(-1)) {
        hint.textContent = "That move leaves an invalid digit. Try another position.";
        return;
      }
      entry.value = result.join("");
      feedback.textContent = "";
      drawMatches(start,entry.value);
      entry.readOnly = true;
      scene.lastElementChild.textContent = `Your move: ${entry.value}.`;
    }

    [...start].forEach((value,i) => {
      const digit = document.createElement("div");
      digit.className = "match-digit";
      board.append(digit);
      positions.forEach(([name,x,y],j) => {
        const slot = document.createElement("button");
        const segment = "abcdefg"[j];
        const wasPresent = segments[value].includes(segment);
        const present = segments[solution ? solution[i] : value].includes(segment);
        slot.type = "button";
        slot.dataset.segment = segment;
        slot.className = x === 50 ? "stick" : "stick vertical";
        slot.style.left = `${x/100}em`;
        slot.style.top = `${y/100}em`;
        slot.classList.toggle("empty",!present);
        slot.classList.toggle("highlight",present && !wasPresent);
        slot.classList.toggle("removed",!present && wasPresent);
        slot.setAttribute("aria-label",`Digit ${i+1}, ${name}, ${present ? "match" : "empty"}`);
        slot.disabled = !!solution;
        slot.onclick = () => choose(slot);
        digit.append(slot);
      });
    });
  }

  function drawRamps(reveal = false) {
    const {start,steps,otherRamps} = current.visual;
    const x = basket => 40 + 80 * current.options.indexOf(String(basket));
    const bottom = 56 + steps.length * 60;
    const route = [start];
    let path = `M${x(start)} 24`;
    const ramps = [...otherRamps];
    steps.forEach((step,row) => {
      const from = route[row], to = from + step;
      ramps.push([row,from,to]);
      route.push(to);
      path += ` V${48+60*row} l${80*step} 30`;
    });
    path += ` V${bottom-11}`;
    const motion = reveal && !matchMedia("(prefers-reduced-motion: reduce)").matches;
    const ball = reveal ? [x(route.at(-1)),bottom-11] : [x(start),24];
    scene.className = "ramps";
    scene.innerHTML = `<svg viewBox="0 0 ${current.options.length*80} ${bottom}" role="img"
      aria-label="Start above ${start}. Ramps from top to bottom: ${steps.map(s => s<0 ? "left" : "right").join(", ")}. Each moves one basket.">
      <defs><radialGradient id="marble" cx="30%" cy="25%" r="75%">
        <stop stop-color="#fff"/><stop offset=".35" stop-color="#ff6554"/><stop offset="1" stop-color="#cd163d"/>
      </radialGradient></defs>
      ${current.options.map(n => `<path d="M${x(n)} 45 V${bottom}" stroke="#416085" stroke-dasharray="3 6"/>`).join("")}
      <text x="${x(start)+22}" y="29" fill="#fff">START</text>
      ${ramps.map(([row,a,b]) => `<g transform="translate(${x(a)} ${62+row*60}) scale(${b-a} 1)" stroke-linecap="round">
        <path d="M0 3 L80 33" stroke="#3577ac" stroke-width="9"/>
        <path d="M0 0 L80 30" stroke="#8ee4ff" stroke-width="6"/>
        <path d="M33 1 L45 6 L37 11" fill="none" stroke="white" stroke-width="3"/>
      </g>`).join("")}
      ${reveal ? `<path d="${path}" fill="none" stroke="#70efbd" stroke-width="3" stroke-dasharray="5 5"/>` : ""}
      <circle cx="${motion ? 0 : ball[0]}" cy="${motion ? 0 : ball[1]}" r="10" fill="url(#marble)" stroke="#ffe1de">
        ${motion ? `<animateMotion path="${path}" begin="indefinite" dur="3s" fill="freeze"/>` : ""}
      </circle></svg>`;
    if (motion) scene.querySelector("animateMotion").beginElement();
    if (reveal) feedback.textContent = `Basket ${current.answer}. Follow the marble: ${route.join(" → ")}.`;
  }

  function drawCalendar({weeks, marked, rotated}) {
    scene.className = "calendar";
    const table = document.createElement("table");
    if (weeks[0].length === 7) {
      const header = table.createTHead().insertRow();
      for (const day of ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]) {
        const th = document.createElement("th");
        th.scope = "col";
        th.textContent = day;
        header.append(th);
      }
    } else table.classList.add("fragment");
    if (rotated) table.classList.add("rotated");
    const body = table.createTBody();
    for (const week of weeks) {
      const row = body.insertRow();
      for (const day of week) {
        const cell = row.insertCell();
        cell.textContent = day ?? "";
        if (day === "?") cell.className = "gap";
        if (marked.includes(day)) {
          cell.className = "marked";
          cell.setAttribute("aria-label", `${day}, marked`);
        }
      }
    }
    scene.append(table);
    if (marked.length) scene.append("Gold = marked dates");
  }

  function dailyTable(rows, shopping) {
    scene.className = "stalls";
    const headings = shopping ? ["Shop","Size","Kurta","Scarf","Fee","Days"] : ["Status","Posted","Lifetime"];
    const table = document.createElement("table");
    const header = table.createTHead().insertRow();
    for (const label of headings) {
      const th = document.createElement("th");
      th.textContent = label;
      header.append(th);
    }
    const body = table.createTBody();
    for (const values of rows) {
      const row = body.insertRow();
      values.forEach((v,i) => row.insertCell().textContent = shopping && i >= 2 && i <= 4 ? `₹${v}` : v);
    }
    scene.append(table);
  }

  function clockFace({hour,minute,target}) {
    const ticks = Array.from({length:60}, (_,i) => {
      const a = i*Math.PI/30;
      return `<path transform="rotate(${i*6})" d="M0 -96v${i%5 ? 4 : 9}" stroke="#344764"/>
        ${i%5 ? "" : `<text x="${74*Math.sin(a)}" y="${-74*Math.cos(a)+5}">${i/5 || 12}</text>`}`;
    });
    scene.innerHTML = `<svg viewBox="-102 -102 204 204" role="img" aria-label="Clock face"
      style="font:700 15px system-ui;text-anchor:middle">
      <circle r="99" fill="white" stroke="#172643" stroke-width="4"/>${ticks.join("")}
      <g stroke-linecap="round">
        <path transform="rotate(${hour})" d="M0 6V-51" stroke="#172643" stroke-width="8"/>
        <path transform="rotate(${minute})" d="M0 6V-84" stroke="#1678d8" stroke-width="4"/>
      </g><circle r="5" fill="#ef7736"/></svg>`;
    scene.append(target);
  }

  function gameGrid(board) {
    const chess = board.length === 64, width = chess ? 8 : 3;
    const grid = document.createElement("div");
    grid.className = "position-grid" + (chess ? " chess" : "");
    grid.style.gridTemplateColumns = `repeat(${width},1fr)`;
    const symbols = {".":"", K:"♔", k:"♚", N:"♘", R:"♖", B:"♗"};
    [...board].forEach((mark,i) => {
      const cell = document.createElement("b");
      cell.style.background = (i%width + Math.floor(i/width))%2 ? "#a1bade" : "#fff";
      cell.textContent = symbols[mark] ?? mark;
      grid.append(cell);
    });
    return grid;
  }

  function mannequin(button,[cap,shirt,jeans,shoes]) {
    button.insertAdjacentHTML("beforeend", `<svg viewBox="0 0 90 158" aria-hidden="true">
      <rect width="90" height="158" rx="12" fill="#eef3ff"/>
      <circle cx="45" cy="25" r="15" fill="#dfb38d"/>
      <g stroke="#23314e" stroke-linejoin="round">
        <path fill="${cap}" d="M28 22Q29 -5 60 12L64 18H74V22Z"/>
        <path fill="${shirt}" d="M30 41H60L82 56L70 72L61 65V89H29V65L20 72L8 56Z"/>
        <path fill="${jeans}" d="M29 89H61L67 139H49L45 104L41 139H23Z"/>
        <path fill="${shoes}" d="M23 139H41V150H12Q12 142 23 139M49 139H67Q78 142 78 150H49Z"/>
      </g></svg>`);
    button.append(`${cap} cap, ${shirt} shirt, ${jeans} jeans, ${shoes} shoes`);
  }

  function display(data) {
    scene.replaceChildren();
    scene.className = "";
    if (data == null) return;
    if (current.category === "Lift stops") {
      scene.className = "panel";
      scene.textContent = `Floor ${data.start} ${data.up ? "↑" : "↓"}`;
      const buttons = document.createElement("div");
      for (let i=0; i<data.top; i++) {
        const floor = data.top-4*(Math.floor(i/4)+1)+i%4+1;
        const button = document.createElement("b");
        button.textContent = floor;
        if (data.lit.includes(floor)) {
          button.className = "lit";
          button.setAttribute("aria-label", `${floor} selected`);
        }
        buttons.append(button);
      }
      const legend = document.createElement("small");
      legend.textContent = "Yellow = selected floors";
      scene.append(buttons,legend);
      return;
    }
    if (current.category === "Changing-room returns") {
      scene.className = "tags";
      data.tags.forEach((tag,i) => {
        const card = document.createElement("b"), icon = document.createElement("i");
        icon.textContent = ["👕","👗","👖","👚"][i%4];
        card.append(icon,tag);
        scene.append(card);
      });
      return;
    }
    if (current.category === "Analogue clock check") return clockFace(data);
    if (current.category === "Shopping cart") return dailyTable(data.rows,true);
    if (current.category === "Status expiry") return dailyTable(data.rows,false);
    if (current.category === "Dress the mannequin") return;
    if (current.category === "Board game moves") {
      scene.append("Current board",gameGrid(data.board));
      return;
    }
    if (current.category === "Calendars" && data.weeks) return drawCalendar(data);
    if (current.category === "Ball and ramps" && data.steps) return drawRamps();
    if (current.category === "Water flow") return;
    if (current.category === "Matchsticks") return drawMatches(data);
    if (current.category === "Mini Sudoku") return drawSudoku(data);
    if (current.category === "Counting squares") return drawWindows(data);
    if (current.category === "Elimination puzzles") return drawStalls(data);
    if (current.category === "3D views") return projections(data);
    if (current.category === "Numbered dice") scene.className = "dice";
    if (current.category === "Emoji puzzles") scene.className = "emoji";
    if (current.category === "Colour and word matching") {
      for (const [word,ink] of data) {
        const label = document.createElement("span");
        label.textContent = word.toUpperCase();
        label.style.color = ink;
        label.setAttribute("aria-label", `${word} in ${ink}`);
        scene.append(label);
      }
    } else if (Array.isArray(data)) {
      const grid = /Word search|Hidden objects|Shadow matching|Rotated objects|Visual counting|Cube folding/.test(current.category);
      scene.textContent = data.map(row => Array.isArray(row) ? row.join(" – ") : row)
        .join(grid || Array.isArray(data[0]) ? "\n" : "   ");
      colourCards(scene);
    } else if (typeof data === "object") {
      scene.textContent = Object.entries(data).map(([item,colour]) => `${item}: ${colour}`).join("\n");
    } else scene.textContent = data;
  }

  function prepareQuestion() {
    feedback.textContent = entry.value = "";
    entry.readOnly = false;
    el("choices").replaceChildren();
    if (current.preview != null) {
      el("play").hidden = true;
      el("recall").hidden = false;
      el("prompt").textContent = "Memorise this before viewing the question.";
      display(current.preview);
    } else ask();
  }

  function ask() {
    el("recall").hidden = true;
    el("play").hidden = false;
    el("prompt").textContent = current.question;
    display(current.visual);
    entry.hidden = !!current.options;
    const models = current.category === "3D views";
    const pictures = ["Board game moves","Dress the mannequin"].includes(current.category);
    el("choices").classList.toggle("pictures", pictures);
    const tanks = current.category === "Water flow";
    const baskets = scene.classList.contains("ramps");
    el("choices").classList.toggle("baskets", baskets);
    el("choices").classList.toggle("tanks", tanks);
    el("choices").classList.remove("revealed");
    el("choices").classList.toggle("models", models);
    el("rotate").hidden = !models;
    for (const value of current.options || []) {
      const choice = document.createElement("button");
      choice.type = "button";
      choice.textContent = value;
      if (baskets) choice.setAttribute("aria-label", `Basket ${value}`);
      colourCards(choice);
      if (pictures) {
        const picture = current.visual.choices[current.options.indexOf(value)];
        if (current.category === "Board game moves") choice.append(gameGrid(picture));
        else mannequin(choice,picture);
      }
      choice.onclick = () => {
        if (baskets && el("choices").querySelector(".solution")) drawRamps();
        if (tanks && el("choices").classList.contains("revealed")) drawTanks();
        entry.value = value;
        feedback.textContent = "";
        for (const b of el("choices").children) {
          b.classList.remove("solution");
          b.setAttribute("aria-pressed", b === choice);
        }
      };
      el("choices").append(choice);
    }
    if (models) drawModels(false);
    if (tanks) drawTanks();
  }

  function normalize(value) {
    const text = value.trim().toLowerCase().replace(/[\[\],;\s]+/g," ").trim();
    return current.category === "Mini Sudoku" ? text.replaceAll(" ","") : text;
  }

  function revealAnswer() {
    if (current.category === "Matchsticks") drawMatches(current.visual, current.answer);
    if (current.category === "Mini Sudoku") drawSudoku(current.visual, current.answer);
    const baskets = scene.classList.contains("ramps");
    if (current.category === "3D views" || baskets || el("choices").classList.contains("pictures")) {
      el("choices").children[current.options.indexOf(current.answer)].classList.add("solution");
    }
    feedback.className = "";
    feedback.textContent = `Answer: ${current.answer}`;
    if (baskets) drawRamps(true);
    if (current.category === "Water flow") {
      drawTanks(true);
      const {capacity,inlet,extra,blocked,drain} = current.visual[Number(current.answer)-1];
      const net = inlet + (blocked ? 0 : extra) - drain;
      const calculation = `${inlet}${extra && !blocked ? ` + ${extra}` : ""}${drain ? ` − ${drain}` : ""}`;
      feedback.textContent = `Tank ${current.answer} fills first. `
        + (blocked ? "Ignore the blocked tap. " : "")
        + (drain ? `Net flow: ${calculation} = ${net} L/min. ` : "")
        + `${capacity} L ÷ ${net} L/min = ${capacity/net} minutes.`;
    }
    if (current.explanation) feedback.append(document.createElement("br"), current.explanation);
  }
