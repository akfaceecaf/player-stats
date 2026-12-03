(() => {
  const SKIP_SELECTORS = "style, script, button";

  const highlight = new Highlight();
  const mappedNodes = new Map();
  CSS.highlights.set("player-highlight", highlight);

  // function to create element and add id, className
  function el(tagName, className, id) {
    const element = document.createElement(tagName);
    if (className != null) element.className = className;
    if (id != null) element.id = id;
    return element;
  }

  let toast = null;
  let toastTimer = null;

  function showToast(text) {
    toast?.remove();
    clearTimeout(toastTimer);
    toast = el("div", "toast");
    toast.textContent = text;
    shadow.appendChild(toast);
    toastTimer = setTimeout(() => toast?.remove(), 3000);
  }

  // POPUP
  const host = el("div", null, "host");
  const shadow = host.attachShadow({ mode: "closed" });
  const sheet = new CSSStyleSheet();
  sheet.replaceSync(`
  * {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
  font-family: Verdana, sans-serif, Helvetica;
  }

  h1 {
    font-size: 1.3rem;
  }

  p {
    font-size: 0.8rem;
  }

  .popup {
    z-index: 999999;
    position: absolute;
    width: 450px;
    max-height: 300px;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    padding: 0.5rem;
    margin: 0.5rem;
    border: 1px solid black;
    color: black;
    background-color: white;
    box-shadow: 0 8px 8px rgba(0, 0, 0, 0.2);
  }

  .meta {
    display: grid;
    grid-template-columns: minmax(0, 3fr) minmax(0, 4fr);
    gap: 0.5rem;
  }

  .player-image {
    width: 100%;
  }

  .metadata {
    display: flex;
    flex-direction: column;
    overflow-wrap: break-word;
    padding: 0.25rem;
    gap: 0.25rem;
  }

  .summary {
    border: 1px solid black;
  }

  .summary-heading {
    margin-bottom: 0.3rem;
    color: rgb(143, 84, 0);
  }

  .summary-text {
    color: gray;
  }

  .tbl-toggle-container {
    display: flex;
    gap: 0.5rem;
    margin: 0.5rem 0rem
  }

  .tbl-toggle-btn {
    padding: 0.25rem;
    font-size: 0.7rem;
    background-color: rgb(238, 238, 238);
    color: rgb(165, 35, 34);
    border: 1px solid black;
  }

  .tbl-toggle-btn:not(.is-selected):hover {
    color: rgb(255, 255, 255);
    background-color: rgb(120, 120, 120);
  }

  .tbl-toggle-btn.is-selected {
    color: rgb(255, 255, 255);
    background-color: rgb(143, 84, 0);
    border: 1px solid black;
  } 
  
  .stats-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.7rem;
    border: 1px solid black;
  }

  .stats-table-col-head {
    font-weight: bold;
    background-color: rgb(238, 238, 238);
    color: rgb(165, 35, 34);
  }

  .stats-table-cell {
    padding: 2px;
    gap: 0px;
    border: 1px solid black;
  }

  .toast {
    z-index: 9999999;
    position: fixed;
    right: 14px;
    bottom: 14px;
    font-size: 0.8rem;
    padding: 8px;
    color: white;
    background-color: rgb(65, 65, 65);
    border-radius: 5px;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
  }
  `);
  shadow.adoptedStyleSheets = [sheet];
  document.documentElement.append(host);

  let popup;
  let popupPlayer;
  let popupData;

  // create a popup to display player's stats
  async function showPopup(player) {
    if (!player) return;
    popupPlayer = player;
    const response = await chrome.runtime.sendMessage({
      type: "lookup",
      playerId: player.player.playerId,
    });

    if (!response.ok) {
      showToast(response.message);
      return;
    }

    // if hovered player changes while looking up player data, then don't show popup and reset
    if (popupPlayer !== hoveredPlayer) {
      popupPlayer = null;
      return;
    }
    popupData = response.data;

    // render popup once all data is returned and loaded
    renderPopup();
  }

  function closePopup() {
    popupPlayer = null;
    popupData = null;
    popup.remove();
  }

  const TABLE_FIELD_MAP = {
    Season: { key: "seasonId", format: "string" },
    Team: { key: "teamAbv", format: "string" },
    G: { key: "gp", format: "int" },
    PTS: { key: "pts", format: "float" },
    REB: { key: "reb", format: "float" },
    AST: { key: "ast", format: "float" },
    STL: { key: "stl", format: "float" },
    BLK: { key: "blk", format: "float" },
    "FG%": { key: "fgPct", format: "percent" },
    "FG3%": { key: "fg3Pct", format: "percent" },
    "FT%": { key: "ftPct", format: "percent" },
  };

  const FORMAT_MAP = {
    string: (s) => s,
    int: (s) => s,
    float: (s) => s.toFixed(1),
    percent: (s) =>
      new Intl.NumberFormat("en-US", {
        style: "percent",
        minimumFractionDigits: 1,
        maximumFractionDigits: 1,
      }).format(s),
    fullDate: (s) =>
      new Intl.DateTimeFormat("en-US", {
        month: "long",
        day: "numeric",
        year: "numeric",
      }).format(Date.parse(s)),
  };

  function formatData(value, format) {
    return FORMAT_MAP[format](value);
  }

  const METADATA_MAP = {
    Position: "position",
    Team: "teamName",
    Weight: "weight",
    Height: "height",
    BirthDate: "birthDate",
    Country: "country",
    ImageUrl: "imageUrl",
  };

  const CAREER_PER_GAME_TABLES = [
    { name: "Regular Season", key: "PerGameSeasonTotalsRegularSeason" },
    { name: "Playoffs", key: "PerGameSeasonTotalsPostSeason" },
  ];

  // renders the popup
  function renderPopup() {
    if (!popupPlayer || !popupData) return;
    popup?.remove();

    popup = el("div", "popup");

    const meta = el("div", "meta");
    // ***MEDIA DIV
    const media = el("div", "media-item");
    const img = el("img", "player-image");
    img.setAttribute("src", popupData[METADATA_MAP["ImageUrl"]]);
    media.appendChild(img);
    meta.appendChild(media);

    // ***Metadata DIV
    const div = el("div", "metadata");
    const h1 = el("h1");
    h1.textContent = `${popupPlayer.player.firstName} ${popupPlayer.player.lastName}`;
    const p1 = el("p");
    p1.innerHTML = `<strong>Position:</strong> ${popupData.metadata[METADATA_MAP["Position"]]}`;
    const p2 = el("p");
    p2.textContent = `${popupData.metadata[METADATA_MAP["Height"]]}, ${popupData.metadata[METADATA_MAP["Weight"]]}lb`;
    const p3 = el("p");
    p3.innerHTML = `<strong>Team:</strong> ${popupData.metadata[METADATA_MAP["Team"]]}`;
    const p4 = el("p");
    p4.innerHTML = `<strong>Born:</strong> ${formatData(popupData.metadata[METADATA_MAP["BirthDate"]], "fullDate")}`;
    const p5 = el("p");
    p5.innerHTML = `<strong>Country:</strong> ${popupData.metadata[METADATA_MAP["Country"]]}`;
    div.append(h1, p1, p2, p3, p4, p5);
    meta.appendChild(div);

    // **Summary DIV
    const summary = el("div", "table-wrapper", "summary");

    // ***Summary Heading
    const summaryHeading = el("div", "summary-heading");
    const h2 = el("h2");
    h2.textContent = "Summary";
    summaryHeading.appendChild(h2);
    summary.appendChild(summaryHeading);

    const careerTblToggleContainer = el("div", "tbl-toggle-container");
    for (let t of CAREER_PER_GAME_TABLES) {
      const btn = el("button", "tbl-toggle-btn", t.key);
      btn.textContent = t.name;
      btn.addEventListener("click", () => {
        if (tblKey != t.key) {
          popupTblContainer?.remove();
          tblKey = t.key;
          setToggleState();
          renderTable();
        }
      });
      careerTblToggleContainer.append(btn);
    }
    summary.append(careerTblToggleContainer);

    function setToggleState() {
      for (let btn of careerTblToggleContainer.childNodes) {
        if (btn.id == tblKey) btn.classList.add("is-selected");
        else btn.classList.remove("is-selected");
        console.log(btn.classList);
      }
    }

    let popupTblContainer;
    let tblKey = "PerGameSeasonTotalsRegularSeason";
    setToggleState();

    function renderTable() {
      const tblContainer = el("div", "summary-table-container");
      const data = popupData.stats[tblKey];
      if (!data || data.length == 0) {
        const emptyDataText = el("p", "summary-text");
        emptyDataText.innerHTML = "<i>No data to show.</i>";
        tblContainer.appendChild(emptyDataText);
      } else {
        // ***Summary Table
        const tbl = el("table", "stats-table", "summary");
        const tblBody = el("tbody");
        const cols = Object.keys(TABLE_FIELD_MAP);
        const row = el("tr", "stats-table-col-head");
        // Column Names
        cols.forEach((col) => {
          const cell = el("td", "stats-table-cell");
          const cellText = document.createTextNode(col);
          cell.appendChild(cellText);
          row.appendChild(cell);
        });
        tblBody.appendChild(row);

        // Row Values
        data.forEach((_, i) => {
          const row = el("tr", "stats-table-row");

          cols.forEach((col) => {
            const cell = el("td", "stats-table-cell");
            const { key, format } = TABLE_FIELD_MAP[col];
            const cellText = document.createTextNode(
              data[i][key] != null ? formatData(data[i][key], format) : "N/A",
            );
            cell.appendChild(cellText);
            row.appendChild(cell);
          });
          tblBody.appendChild(row);
        });
        tbl.appendChild(tblBody);
        tblContainer.appendChild(tbl);
      }
      summary.append(tblContainer);
      popupTblContainer = tblContainer;
    }
    renderTable();
    popup.append(meta, summary);

    // create a bounding box around the name to visualize area
    const clientRect = popupPlayer.range.getBoundingClientRect();
    popup.style.left = `${clientRect.left + window.scrollX}px`;
    popup.style.top = `${clientRect.top + window.scrollY}px`;
    shadow.appendChild(popup);
    positionPopup(popup, popupPlayer.range);
  }

  function positionPopup(popup, range) {
    const { width, height } = popup.getBoundingClientRect();
    const clientRect = range.getBoundingClientRect();

    const margin = 25;
    const left = Math.max(
      margin,
      Math.min(clientRect.left, window.innerWidth - width - margin),
    );
    const top = Math.max(
      margin,
      Math.min(clientRect.top, window.innerHeight - height - margin),
    );
    popup.style.left = `${left + window.scrollX}px`;
    popup.style.top = `${top + window.scrollY}px`;
  }

  function isValid(node) {
    if (
      node.parentElement?.closest(SKIP_SELECTORS) ||
      !(node.nodeValue ?? "").trim()
    )
      return false;
    return true;
  }

  // get list of valid text nodes
  function getValidNodes(root) {
    let walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        if (!isValid(node)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      },
    });
    const nodes = [];
    let node;
    while ((node = walker.nextNode())) nodes.push(node);
    return nodes;
  }

  async function scanNodes(nodes) {
    if (nodes.length == 0) return;

    const origTexts = nodes.map((n) => n.nodeValue);
    const response = await chrome.runtime.sendMessage({
      type: "scan",
      texts: origTexts,
    });
    if (!response.ok) {
      showToast(response.message);
      return;
    }

    // iterate through all nodes, for every valid node add highlight range
    const data = response.data;
    data.forEach((res, i) => {
      // check if text passed for scanning matches the current nodeValue
      // and node is still connected to the page DOM, else skip
      if (
        nodes[i].nodeValue === origTexts[i] &&
        nodes[i].isConnected &&
        res.length > 0
      ) {
        // trace match back to node using index
        const node = nodes[i];
        // handle race condition where callback highlights a node with existing ranges
        // sync mappedNodes with highlight ranges
        // e.g if multiple concurrent scan operations on the same node, each should clear any existing
        // highlight before updating mappedNodes
        untrackNode(node);

        const matches = [];
        // for each match create a new range, add to highlight
        res.forEach(({ start, end, text, player }) => {
          const range = new Range();
          range.setStart(node, start);
          range.setEnd(node, end);
          highlight.add(range);
          const match = {
            start,
            end,
            node,
            range,
            text,
            player,
          };
          matches.push(match);
        });
        // map node to check if if valid player string at caretPosition
        mappedNodes.set(node, matches);
      }
    });
  }

  // scan document text elements and send to service worker
  async function scanPage() {
    highlight.clear();
    mappedNodes.clear();

    const nodes = getValidNodes(document.body);
    await scanNodes(nodes);
  }

  // scan on content script startup, then observe changes
  scanPage();

  // remove highlight and mapping
  function untrackNode(node) {
    const matches = mappedNodes.get(node);
    if (matches) {
      matches.forEach(({ range }) => highlight.delete(range));
      mappedNodes.delete(node);
    }
  }

  let allNodesToScan = new Set();
  const DEBOUNCE_TIMEOUT = 500;
  const MAX_WAIT_TIMEOUT = 1500;

  function debounce(func, timeout, maxWait) {
    let timer, maxTimer;
    return () => {
      clearTimeout(timer);
      timer = setTimeout(() => {
        clearTimeout(maxTimer);
        maxTimer = null;
        func();
      }, timeout);
      if (maxWait && !maxTimer) {
        maxTimer = setTimeout(() => {
          clearTimeout(timer);
          maxTimer = null;
          func();
        }, maxWait);
      }
    };
  }

  const scanMutations = debounce(
    () => {
      scanNodes([...allNodesToScan.values()]);
      allNodesToScan.clear();
    },
    DEBOUNCE_TIMEOUT,
    MAX_WAIT_TIMEOUT,
  );

  let observer = new MutationObserver((mutations, observer) => {
    function getAllTextNodes(nodes) {
      let validNodes = [];
      nodes.forEach((root) => {
        if (isValid(root)) validNodes.push(root);
        else validNodes = [...validNodes, ...getValidNodes(root)];
      });
      return validNodes;
    }

    let nodesToScan = new Set();
    for (let mutation of mutations) {
      if (mutation.type === "childList") {
        // for each add / remove, get the full list of childNodes
        const { addedNodes, removedNodes } = mutation;
        let validAddNodes = getAllTextNodes(addedNodes);
        let validRemoveNodes = getAllTextNodes(removedNodes);

        validRemoveNodes.forEach((node) => untrackNode(node));
        validAddNodes.forEach((node) => nodesToScan.add(node));
      } else if (mutation.type === "characterData") {
        untrackNode(mutation.target);
        if (isValid(mutation.target)) {
          nodesToScan.add(mutation.target);
        }
      }
    }
    if (nodesToScan.size > 0) {
      for (let node of nodesToScan) {
        allNodesToScan.add(node);
      }
      scanMutations();
    }
  });

  observer.observe(document.body, {
    childList: true,
    subtree: true,
    characterData: true,
  });

  // EVENT LISTENERS

  // add event listener for scan on click
  chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message === "scan") {
      scanPage();
    } else {
      showToast("Invalid message");
    }
  });

  // check if there is a caret position from a point
  function onCaret(x, y) {
    if (document.caretPositionFromPoint) {
      const range = document.caretPositionFromPoint(x, y);
      if (range) {
        return { node: range.offsetNode, offset: range.offset };
      } else {
        return;
      }
    }
  }

  // check that the coordinate is in a range rect box
  function onRange(x, y, range) {
    const rects = [...range.getClientRects()];
    return rects.some(
      (r) => x >= r.left && x <= r.right && y >= r.top && y <= r.bottom,
    );
  }

  function onPlayer(x, y) {
    const caret = onCaret(x, y);
    if (caret) {
      // check if node and range is in valid map
      const players = mappedNodes.get(caret.node);
      if (players) {
        const player = players.find((m) => onRange(x, y, m.range));
        if (player) {
          return player;
        }
      }
    }
    return null;
  }

  const POPUP_DELAY = 1000;
  let timeoutId;
  let hoveredPlayer;
  let lastX = 0;
  let lastY = 0;
  // let pointerTicking = false;

  // add event listener for mouse pointer position
  document.addEventListener("pointermove", (e) => {
    // check if pointer is on a valid player node and range
    lastX = e.clientX;
    lastY = e.clientY;

    clearTimeout(timeoutId);
    hoveredPlayer = null;
    timeoutId = setTimeout(() => {
      hoveredPlayer = onPlayer(lastX, lastY);
      if (hoveredPlayer) {
        showPopup(hoveredPlayer);
      }
    }, POPUP_DELAY);
  });

  document.addEventListener("pointerdown", (e) => {
    if (popup && !e?.composedPath().includes(host)) {
      closePopup();
    }
  });

  document.addEventListener("scroll", (e) => {
    if (popup) closePopup();
  });
})();
