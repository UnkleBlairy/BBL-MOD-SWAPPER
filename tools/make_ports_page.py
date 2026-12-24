#!/usr/bin/env python3
"""Build ports/index.html: the ports page, in the guide's look (its head and logo script are reused).
Run from anywhere: python3 tools/make_ports_page.py. Edit PORTS below to add or update a port."""
import html, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import base64
FORM_B64 = "YmxhaXJlbHlvbnNAZ21haWwuY29t"   # put together in the browser: not readable in the page source
PAGE = "https://unkleblairy.github.io/BBL-MOD-SWAPPER/ports/"

# stem, name, version, by, by link, what it is, status (UNCONFIRMED until someone other than its porter tests it)
PORTS = [
    ("JAMBOX", "BBL Jam Box", "1.0.1", "Blairy (blairysbeatlab)", "https://github.com/UnkleBlairy/BBL-JAM-BOX",
     "Live-jamming groovebox: 6 tracks, p-locks, trig conditions, the Sample Lab.", "UNCONFIRMED"),
    ("FELUCCA", "Felucca", "1.8.1", "Hügelton Instruments", "https://github.com/hugelton/Felucca",
     "Four-track synth groovebox: FM, analog, wavetable and drum engines, a step sequencer and songs.", "UNCONFIRMED"),
    ("JIANT", "JIANT FM", "10.8.42", "juanjiant-bit", "https://github.com/juanjiant-bit/JIANT",
     "Six tracks, eleven synth engines, a 64-step sequencer, songs and a generator.", "UNCONFIRMED"),
    ("SLOOP", "SLOOP", "2.8.5", "isod89", "https://github.com/isod89/sloop-fm1",
     "Four-track groovebox: three synths and a drum machine, 37 kits, your own samples through the Sample Lab (FX + GLO).", "UNCONFIRMED"),
    ("X0X", "X0X", "1.3", "Charles Vestal", "https://github.com/charlesvestal/fm1-x0x",
     "A 909, an 808, two 303s with an acid generator and a breakbeat player, all at once.", "UNCONFIRMED"),
]

g = open(os.path.join(ROOT, "guide/index.html"), encoding="utf-8").read()
head = g[:g.index("</style>")].replace("<title>BBL Mod Swapper build guide</title>", "<title>BBL Mod Swapper ports</title>")
logo = g[g.index("<script>", g.index("<footer")):g.index("</script>", g.index("<footer")) + 9]
prompt = open(os.path.join(ROOT, "ports/PORTING_PROMPT.md"), encoding="utf-8").read()
prompt = re.search(r"```text\n(.*?)```", prompt, re.S).group(1).strip()

def mb(stem):
    return os.path.getsize(os.path.join(ROOT, f"ports/{stem}/{stem}.zip")) / 1e6

css = """
.btn { display: inline-block; background: var(--pink); color: #000; text-decoration: none; padding: 6px 14px; border: 0;
  font: inherit; cursor: pointer; }
.btn:hover, .btn:focus-visible { background: #000; color: #fff; outline: none; }
.btn.big { font-size: 18px; padding: 10px 18px; }
.port { border-top: 2px solid #000; padding: 12px 0 4px; }
.port:first-of-type { border-top: 0; padding-top: 0; }
.port .row { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 12px; margin-bottom: 4px; }
.port .name { font-size: 20px; }
.port .ver { color: #555; }
.chip { font-size: 13px; white-space: nowrap; padding: 1px 8px; border: 2px solid #c8006a; color: #c8006a; }
.chip.ok { border-color: #000; color: #000; }
.port .by { font-size: 14px; color: #444; margin-bottom: 6px; }
.port p { margin-bottom: 8px; }
.size { font-size: 13px; color: #555; margin-left: 8px; }
form { display: grid; gap: 12px; }
label { display: grid; gap: 4px; font-size: 14px; }
label span { color: #c8006a; }
input, select, textarea { font: 15px/1.4 "BLBPixel", ui-monospace, monospace; letter-spacing: .03em; color: #000;
  background: #fff; border: 2px solid #000; padding: 6px 8px; border-radius: 0; width: 100%; box-sizing: border-box; }
input:focus, select:focus, textarea:focus { outline: 3px solid var(--pink); outline-offset: 0; }
textarea { min-height: 120px; resize: vertical; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
@media (max-width: 520px) { .two { grid-template-columns: 1fr; } }
.hp { position: absolute; left: -9999px; }
.sent { background: var(--pink); color: #000; padding: 10px 14px; margin: 18px 0 0; display: none; }
.btn.sm { padding: 2px 10px; font-size: 14px; }
a.src { font-size: 13px; color: #555; }
#list td { vertical-align: middle; }
#list td:last-child { white-space: nowrap; }
#list .ver { color: #777; font-size: 13px; }
#find { margin-bottom: 10px; width: calc(100% - 32px); }
#up-list label { display: flex; gap: 10px; align-items: baseline; font-size: 15px; padding: 4px 0; border-bottom: 1px solid #ddd; }
#up-list input { width: auto; }
#up-list .ver { color: #555; }
#up-msg { margin: 10px 0; }
pre.prompt { background: #000; color: #fff; padding: 12px; font: 13px/1.45 ui-monospace, monospace; white-space: pre-wrap;
  max-height: 320px; overflow: auto; margin-bottom: 10px; }
"""

MORE = [l.rstrip("\n").split("\t") for l in open(os.path.join(ROOT, "tools/more_ports.tsv"), encoding="utf-8") if l.strip()]
MORE.sort(key=lambda r: r[1].lower())
SRC = "https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/tree/gh-pages/source/ports/"
# one list: the popular ones first (porter-tested), then the rest A-Z (untested)
ROWS = [(st, n, v, by, link, "GPL", f"{SRC}{st.lower()}", "porter tested") for st, n, v, by, link, what, status in PORTS] + \
       [(st, n, v, own, url, lic, f"{st}/{st}-source.zip", "starts ok" if x[1:2] == ["STARTED"] else "untested") for st, n, v, own, url, lic, *x in MORE]
MIDI = {r[0] for r in MORE if r[6:7] == ["MIDI"]} | {r[0] for r in PORTS}   # (with the top four) rebuilt with MIDI (USB + the FM-1's jack), 28 Nov 2026
# BBL Jam Box first (Blairy's), the rest A to Z, as the menu
ROWS.sort(key=lambda r: (r[0] != "JAMBOX", r[1].casefold()))
rows = []
for stem, name, ver, owner, url, lic, src, stat in ROWS:
    dl = ' download' if src.endswith('.zip') else ' target="_blank" rel="noopener"'
    cls = "chip" if stat == "untested" else "chip ok"
    rows.append(f"""    <tr data-n="{html.escape((name + ' ' + owner).lower())}"><td>{html.escape(name)} <span class="ver">{html.escape(ver)}</span></td>
      <td><a href="{url}" target="_blank" rel="noopener">{html.escape(owner)}</a> <span class="ver">{lic}</span></td><td><span class="{cls}">{stat}</span>{' <span class="chip ok">MIDI</span>' if stem in MIDI else ''}</td>
      <td><a class="btn sm" href="{stem}/{stem}.zip" download>DOWNLOAD</a> <a class="src" href="{src}"{dl}>source</a></td></tr>""")
# ports/latest.json: what the card updater compares against (each zip's own .R1 header: its image crc + version)
import json, struct, zipfile
latest = {}
for stem, name, ver, *_ in ROWS:
    try:
        with zipfile.ZipFile(os.path.join(ROOT, f"ports/{stem}/{stem}.zip")) as z:
            h = z.open(f"ROMS/{stem}.R1").read(96)
    except (OSError, KeyError):
        continue
    if h[:8] != b"FM1ROM02":
        continue
    latest[stem] = {"name": name, "version": ver, "crc": "%08x" % struct.unpack_from("<I", h, 16)[0]}
RETIRED = {"X0X13": "X0X", "JIANT10": "JIANT"}   # old duplicates: the card updater offers to remove them
json.dump({"ports": latest, "retired": RETIRED}, open(os.path.join(ROOT, "ports/latest.json"), "w"), indent=0)
opts = "\n".join([f'          <option>{html.escape(n)} {v}</option>' for _, n, v, *_ in PORTS] + [f'          <option>{html.escape(n)} {v}{"" if x[7:8] == ["STARTED"] else " (untested)"}</option>' for x in MORE for n, v in [x[1:3]]])

body = f"""{css}</style>
</head>
<body>
<main>
<header class="top">
  <canvas id="logo" width="240" height="214" aria-label="BBL MOD SWAPPER"></canvas>
  <div><h1>PORTS</h1><p>Firmwares for your Mod Swapper. Download, copy to the SD card, pick them in the menu.</p></div>
</header>

<nav class="toc">
  <a href="#list">PORTS ({len(ROWS)})</a><a href="#update">UPDATE MY CARD</a><a href="#card">ONTO THE CARD</a><a href="#report">REPORT</a><a href="#port">PORT YOUR OWN</a><a href="../guide/">BUILD GUIDE</a>
</nav>

<div class="sent" id="sent" role="status">Thanks! Your report is on its way to Blairy.</div>

<section class="pop" id="list">
  <h2>Ports ({len(ROWS)})</h2>
  <p><button class="btn big" type="button" id="all">DOWNLOAD ALL</button><span class="size" id="all-size">every port on this page, in one zip</span></p>
  <p class="note"><b>porter tested</b> = its porter ran it on a Mod Swapper. <b>starts ok</b> = it started and ran on a Mod Swapper, but hasn't been played much yet. <b class="pink">untested</b> = built but not tried on hardware yet: some will work, some won't. Tried one? <a href="#report">Tell us</a>, it helps everyone.</p>
  <input id="find" type="search" placeholder="Search {len(ROWS)} ports by name or author..." aria-label="Search ports">
  <div class="tbl"><table>
    <tr><th>Port</th><th>Original by</th><th>Status</th><th></th></tr>
{chr(10).join(rows)}
  </table></div>
  <p class="note">Every one keeps its original authors' credits and licence. "source" is the code the build was made from, with the porting changes.
  <span class="chip ok">MIDI</span> = the Teensy's USB works as a MIDI port, in and out (plug it into a computer). The FM-1's own MIDI jack works as MIDI in too, with Mod Swapper 1.2 (<a href="../webapp/installer/">installer</a>).</p>
</section>

<section class="pop" id="update">
  <h2>Update my card</h2>
  <p>Already have ports on your SD card? This checks every one against this page and updates the ones that have a newer version. You see the list first and choose.</p>
  <ol>
    <li>Put the Mod Swapper's SD card in your computer.</li>
    <li>Press <b>CHECK MY CARD</b> and pick the SD card (or its <kbd>ROMS</kbd> folder). Let the page change files when it asks.</li>
  </ol>
  <p><button class="btn big" type="button" id="scan">CHECK MY CARD</button></p>
  <p id="up-msg" class="note" role="status"></p>
  <div id="up-list"></div>
  <p><button class="btn big" type="button" id="up-go" hidden>UPDATE</button></p>
  <p class="note">Works in Chrome or Edge on a computer. Other browsers: use <b>DOWNLOAD ALL</b> above and copy its <kbd>ROMS</kbd> folder over yours (your saves are kept: they live in the card's <kbd>DATA</kbd> folder).</p>
</section>

<section class="pop" id="card">
  <h2>Onto the SD card</h2>
  <ol>
    <li>Press <b>DOWNLOAD</b> on a port, or <b>DOWNLOAD ALL</b>.</li>
    <li>Unzip it. Inside is a folder called <kbd>ROMS</kbd>.</li>
    <li>Copy that <kbd>ROMS</kbd> folder to the top of your SD card. If the card asks, let the files go in with the ones already there.</li>
    <li>Card back in the Teensy, switch the FM-1 on, pick the port in the menu.</li>
  </ol>
  <p class="note">Each port is one file, <kbd>NAME.R1</kbd>. To remove a port, delete it from <kbd>ROMS</kbd>. The menu shows BBL Jam Box first, the rest A to Z. Port files from before release 1.3 don't show: download them again.</p>
  <p class="note">One entry per firmware, kept up to date with its newest version. Got <kbd>X0X13.R1</kbd> or <kbd>JIANT10.R1</kbd> from before? Delete them: <kbd>X0X.R1</kbd> and <kbd>JIANT.R1</kbd> are the newest versions now.</p>
</section>

<section class="pop" id="report">
  <h2>Report</h2>
  <p>A bug, a port that works, a port you made, a question: it goes straight to Blairy's inbox.</p>
  <form id="report-form" action="#" method="POST" enctype="multipart/form-data">
    <input type="hidden" name="_subject" value="Mod Swapper report">
    <input type="hidden" name="_template" value="table">
    <input type="hidden" name="_next" value="{PAGE}?sent=1#sent">
    <input class="hp" type="text" name="_honey" tabindex="-1" autocomplete="off" aria-hidden="true">
    <div class="two">
      <label><span>What is it</span>
        <select name="Type" required>
          <option>Bug</option><option>It works</option><option>New port</option><option>Question</option><option>Other</option>
        </select></label>
      <label><span>Which port</span>
        <select name="Port">
          <option>Not about one port</option>
{opts}
          <option>My own port</option>
        </select></label>
    </div>
    <div class="two">
      <label><span>Your name</span><input name="Name" required autocomplete="name"></label>
      <label><span>Your email (so Blairy can reply)</span><input type="email" name="email" required autocomplete="email"></label>
    </div>
    <div class="two">
      <label><span>Teensy PSRAM</span>
        <select name="PSRAM"><option>Not sure</option><option>None</option><option>One chip</option><option>Two chips</option></select></label>
      <label><span>Your FM-1 (when bought, anything different)</span><input name="FM-1"></label>
    </div>
    <label><span>What happened</span><textarea name="Message" required placeholder="What you did, what you expected, what you got. For a new port: what it is, the original's link and licence, what you tested."></textarea></label>
    <label><span>Attach a file (optional, up to 5 MB): a photo, or a zip of your port</span><input type="file" name="attachment"></label>
    <p><button class="btn big" type="submit">SEND</button></p>
  </form>
</section>

<section class="pop" id="port">
  <h2>Port your own</h2>
  <p>You don't need to be a coder. An AI coding helper (Claude Code, Codex, Cursor and the like) can do the porting.</p>
  <ol>
    <li>Pick an FM-1 firmware whose licence allows it (GPL, MIT and the like).</li>
    <li>Press <b>COPY PROMPT</b>, paste it into your AI helper, and change the first line to the firmware's name and link.</li>
    <li>It builds one <kbd>.R1</kbd> file. Put it on your card and test it.</li>
    <li>Send it with the <a href="#report">form above</a>: choose <b>New port</b> and attach a zip of the <kbd>.R1</kbd> file and your changed source. It goes on this page with your name on it.</li>
  </ol>
  <p><button class="btn big" type="button" id="copy">COPY PROMPT</button></p>
  <pre class="prompt" id="prompt">{html.escape(prompt)}</pre>
  <p class="note">The source code the prompt uses is in the <a href="https://github.com/UnkleBlairy/BBL-MOD-SWAPPER/tree/gh-pages/source" target="_blank" rel="noopener">source folder</a>.</p>
</section>

<footer>
  BBL Mod Swapper by Blairy (blairysbeatlab). Every port keeps its own authors' credits and licence (GPL-3.0). No warranty.<br>
  Not made or supported by M-VAVE or PJRC. M-VAVE, FM-1 and Teensy are trademarks of their respective owners.
</footer>
</main>
{logo}
<script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js"></script>
<script>
// DOWNLOAD ALL: fetch every port's zip, put all their ROMS files in one zip, save it (too big to host as one file)
document.getElementById('all').addEventListener('click', async (e) => {{
  const b = e.target, info = document.getElementById('all-size'), old = info.textContent;
  b.disabled = true;
  // every port's DOWNLOAD link on the page (not the source zips), so new ports are included automatically
  const ALL = [...new Set([...document.querySelectorAll('a.btn[download][href$=".zip"]')].map(a => a.getAttribute('href')))];
  try {{
    const out = new JSZip(); let done = 0, i = 0;
    out.file('READ ME.txt', 'BBL Mod Swapper: every port.\\r\\nCopy the ROMS folder to the top of your SD card.\\r\\nOne file per port (.R1).\\r\\nMost are untested: see ' + location.href.split('#')[0] + '\\r\\n');
    async function worker() {{
      while (i < ALL.length) {{
        const url = ALL[i++];
        const r = await fetch(url);
        if (!r.ok) throw new Error(url);
        const z = await JSZip.loadAsync(await r.arrayBuffer());
        for (const [name, f] of Object.entries(z.files))
          if (!f.dir && name.startsWith('ROMS/')) out.file(name, await f.async('uint8array'));
        info.textContent = 'Fetching ports: ' + (++done) + ' of ' + ALL.length + '...';
      }}
    }}
    await Promise.all([worker(), worker(), worker(), worker()]);
    info.textContent = 'Making the zip...';
    const blob = await out.generateAsync({{type: 'blob', compression: 'STORE'}});
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'BBL-MOD-SWAPPER-ALL-PORTS.zip';
    document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000);
    info.textContent = 'Done: ' + ALL.length + ' ports saved to your Downloads.';
  }} catch (err) {{
    info.textContent = 'Something went wrong (' + err.message + '). Try again, or download them one by one below.';
  }}
  b.disabled = false;
}});
// UPDATE MY CARD: read the header of every .R1 on the card (stem at 72, version at 56, image crc at 16), compare with
// latest.json, list what's newer, write the chosen ones back (each file swapped in only once fully written)
(() => {{
  const msg = document.getElementById('up-msg'), list = document.getElementById('up-list'), go = document.getElementById('up-go');
  const scan = document.getElementById('scan');
  let roms = null, todo = [];
  const str = (b, o, n) => new TextDecoder().decode(b.slice(o, o + n)).replace(/\\0.*$/s, '');
  if (!window.showDirectoryPicker) {{
    scan.disabled = true;
    msg.textContent = 'This browser can\\'t update a card. Open this page in Chrome or Edge on a computer, or use DOWNLOAD ALL.';
    return;
  }}
  scan.addEventListener('click', async () => {{
    list.innerHTML = ''; go.hidden = true; todo = [];
    let dir;
    try {{ dir = await showDirectoryPicker({{mode: 'readwrite', id: 'bbl-card'}}); }} catch (_) {{ return; }}
    try {{
      roms = dir.name.toUpperCase() === 'ROMS' ? dir : await dir.getDirectoryHandle('ROMS');
    }} catch (_) {{
      msg.textContent = 'No ROMS folder there. Pick the SD card itself (or its ROMS folder).'; return;
    }}
    msg.textContent = 'Checking...';
    const latest = await (await fetch('latest.json', {{cache: 'no-store'}})).json();
    let seen = 0, same = 0, other = 0;
    for await (const [fname, h] of roms.entries()) {{
      if (h.kind !== 'file' || !/\\.R1$/i.test(fname)) continue;
      seen++;
      const stem = fname.replace(/\\.R1$/i, '').toUpperCase();
      const head = new Uint8Array(await (await h.getFile()).slice(0, 96).arrayBuffer());
      const ok = str(head, 0, 8) === 'FM1ROM02';
      const ver = ok ? str(head, 56, 16) : 'old';
      const crc = ok ? new DataView(head.buffer).getUint32(16, true).toString(16).padStart(8, '0') : '';
      if (latest.retired[stem]) {{ todo.push({{fname, stem, del: true, note: 'old copy: ' + latest.retired[stem] + '.R1 replaces it'}}); continue; }}
      const L = latest.ports[stem];
      if (!L) {{ other++; continue; }}
      if (L.crc === crc) {{ same++; continue; }}
      todo.push({{fname, stem, note: ver + ' \u2192 ' + L.version + (ver === L.version ? ' (rebuilt)' : ''), name: L.name}});
    }}
    if (!seen) {{ msg.textContent = 'No ports in that ROMS folder.'; return; }}
    if (!todo.length) {{ msg.textContent = 'All ' + same + ' ports are up to date.' + (other ? ' (' + other + ' not from this page left alone.)' : ''); return; }}
    msg.textContent = todo.length + ' to update, ' + same + ' up to date' + (other ? ', ' + other + ' not from this page (left alone)' : '') + '. Untick any you want to keep as they are:';
    todo.forEach((t, i) => {{
      const l = document.createElement('label');
      l.innerHTML = '<input type="checkbox" checked data-i="' + i + '"> <span></span> <span class="ver"></span>';
      l.children[1].textContent = t.del ? 'Remove ' + t.fname : (t.name || t.stem);
      l.children[2].textContent = t.note;
      list.appendChild(l);
    }});
    go.hidden = false; go.textContent = 'UPDATE ' + todo.length;
  }});
  list.addEventListener('change', () => {{
    const n = list.querySelectorAll('input:checked').length;
    go.textContent = 'UPDATE ' + n; go.disabled = !n;
  }});
  go.addEventListener('click', async () => {{
    const pick = [...list.querySelectorAll('input:checked')].map(c => todo[+c.dataset.i]);
    go.disabled = scan.disabled = true;
    let done = 0, bad = [];
    for (const t of pick) {{
      msg.textContent = 'Updating ' + (done + 1) + ' of ' + pick.length + ': ' + t.fname + '...';
      try {{
        if (t.del) await roms.removeEntry(t.fname);
        else {{
          const r = await fetch(t.stem + '/' + t.stem + '.zip', {{cache: 'no-store'}});
          if (!r.ok) throw 0;
          const z = await JSZip.loadAsync(await r.arrayBuffer());
          const data = await z.file('ROMS/' + t.stem + '.R1').async('uint8array');
          const w = await (await roms.getFileHandle(t.fname, {{create: true}})).createWritable();
          await w.write(data); await w.close();
        }}
        done++;
      }} catch (_) {{ bad.push(t.fname); }}
    }}
    list.innerHTML = ''; go.hidden = true; go.disabled = scan.disabled = false;
    msg.textContent = 'Done: ' + done + ' updated.' + (bad.length ? ' Could not update: ' + bad.join(', ') + ' (try CHECK MY CARD again).' : ' Eject the card, put it back in the Teensy.');
  }});
}})();
document.getElementById('report-form').action = 'https://formsubmit.co/' + atob('{FORM_B64}');
document.getElementById('find').addEventListener('input', e => {{
  const q = e.target.value.trim().toLowerCase();
  document.querySelectorAll('#list tr[data-n]').forEach(r => r.style.display = !q || r.dataset.n.includes(q) ? '' : 'none');
}});
if (new URLSearchParams(location.search).has('sent')) document.getElementById('sent').style.display = 'block';
document.getElementById('copy').addEventListener('click', async (e) => {{
  const t = document.getElementById('prompt').textContent;
  try {{ await navigator.clipboard.writeText(t); }} catch (_) {{
    const r = document.createRange(); r.selectNodeContents(document.getElementById('prompt'));
    const s = getSelection(); s.removeAllRanges(); s.addRange(r); document.execCommand('copy');
  }}
  e.target.textContent = 'COPIED'; setTimeout(() => e.target.textContent = 'COPY PROMPT', 2000);
}});
</script>
</body>
</html>
"""
open(os.path.join(ROOT, "ports/index.html"), "w", encoding="utf-8").write(head + body)
print("ports/index.html written")
