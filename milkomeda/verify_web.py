"""Run with python3 milkomeda/verify_web.py using Playwright and local Chrome."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

folder = os.getenv("PAIR_SHOTS")
errors = []
url = (Path(__file__).resolve().parent / "index.html").as_uri()


def shot(p, name):
    if folder:
        p.screenshot(path=Path(folder) / (name + ".png"))


def page(browser, w, h, mobile=False):
    p = browser.new_page(viewport={"width": w, "height": h}, is_mobile=mobile, has_touch=mobile)
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("console", lambda e: errors.append(e.text) if e.type == "error" else None)
    p.set_default_timeout(10000)
    p.goto(url)
    p.wait_for_function("!!window.__PAIR__")
    return p


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", args=["--use-angle=metal"])
    p = page(browser, 1440, 900)
    p.wait_for_timeout(600)
    assert p.evaluate("__PAIR__.st.T") > .001
    p.locator("#play").click()
    assert not p.evaluate("__PAIR__.st.playing")
    assert p.locator("input[type=range]").count() == 1

    # Compare a sample of GPU tracers with a double precision CPU integration.
    test = p.evaluate("""()=>{
      const a=__PAIR__,o=a.orbits[0],dt=.002;
      a.setT(0);const init=a.sample(16);
      const steps=40;let lo=0,hi=1;
      for(let j=0;j<52;j++){const p=.5*(lo+hi);if(a.clock(p)<steps*dt)lo=p;else hi=p}
      a.setT(hi+1e-9);const gpu=a.sample(16);
      let err=0;
      for(let i=0;i<16;i++){
        let p=init.slice(i*6,i*6+3),v=init.slice(i*6+3,i*6+6);
        for(let j=0;j<=steps;j++){
          let r=o.state(j*dt);
          for(let [s,m,h,b,c] of [[-8.1/14.4,5.9e6,45,4e5,2.5],[6.3/14.4,7.6e6,48,5e5,3]]){
            const d=[p[0]-s*r.x,p[1]-s*r.y,p[2]],q=Math.hypot(...d);
            let f=-dt*(j===0?.5:1)*(m/Math.pow(q*q+h*h,1.5)+b/Math.pow(q*q+c*c,1.5));
            v=v.map((x,k)=>x+f*d[k]);
          }
          if(j!==steps)p=p.map((x,k)=>x+v[k]*dt);
        }
        err=Math.max(err,Math.hypot(...p.map((x,k)=>x-gpu[6*i+k])));
      }
      a.setT(.385);let first=a.sample(64);
      a.setT(.85);a.setT(.71);a.setT(.385);
      return {err,stable:first.every((v,i)=>v===a.sample(64)[i]),gl:a.gl.getError()};
    }""")
    print("CPU / GPU maximum error (kpc), reversible seek", test, flush=True)
    assert test["err"] < .002 and test["stable"] and not test["gl"]
    shot(p, "tails")
    p.locator("#origin").click()
    p.locator("#sun").click()
    p.wait_for_timeout(180)
    assert p.locator("#trail").is_visible()
    assert p.locator("#trail path").get_attribute("d").count("L") == 72
    shot(p, "trace")
    t = p.evaluate("__PAIR__.st.T")
    p.locator("#pass").click()
    p.wait_for_timeout(250)
    assert p.evaluate("__PAIR__.st.T") == t
    assert p.locator("#lens").is_enabled()
    p.locator("#lens").click()
    p.wait_for_timeout(100)
    assert p.locator("#lens").inner_text() == "原比例"
    p.locator("#details").click()
    assert p.locator("#modelChart").bounding_box()["height"] > 120
    shot(p, "lab")
    p.keyboard.press("Escape")
    p.locator("#sun").click()
    p.locator("#origin").click()
    p.locator("#lens").click()
    p.locator("#merge").click()
    p.locator("#ticks button").nth(2).click()
    p.wait_for_timeout(910)
    assert abs(p.evaluate("__PAIR__.st.T") - .308) < 1e-7
    p.mouse.move(600, 356)
    p.mouse.down()
    p.mouse.move(795, 442, steps=4)
    p.mouse.up()
    p.mouse.wheel(0, -240)
    p.wait_for_timeout(100)
    assert p.evaluate("__PAIR__.st.zoom>1.1&&Math.abs(__PAIR__.st.pan[0])>.1")
    p.locator("#home").click()
    assert p.evaluate("__PAIR__.st.zoom===1&&__PAIR__.st.pan[0]===0")
    p.locator("#quality").click()
    p.wait_for_timeout(320)
    assert p.evaluate("__PAIR__.st.quality===2 && __PAIR__.gl.getError()===0")
    p.locator("#hide").click()
    p.keyboard.press("Escape")
    p.locator("#speed").click()
    p.locator("#replay").click()
    assert p.evaluate("__PAIR__.st.T<.06 && __PAIR__.st.playing")
    p.close()

    p = page(browser, 390, 844, True)
    p.locator("#scrub").tap(position={"x": 141, "y": 18})
    p.wait_for_timeout(160)
    assert .34 < p.evaluate("__PAIR__.st.T") < .43
    p.locator("#play").tap()
    p.locator("#pass").tap()
    p.wait_for_timeout(100)
    assert p.evaluate("__PAIR__.st.scenario") == 1
    p.locator("#merge").tap()
    layout_errors = []
    for w, h in [(320, 568), (360, 720), (390, 844), (430, 932), (844, 390),
                 (668, 768), (768, 1024), (1024, 768), (1280, 720), (1440, 900)]:
        p.set_viewport_size({"width": w, "height": h})
        for index, pos in enumerate([0, .209, .308, .385, .881, 1]):
            result = p.evaluate("""([i,t])=>{
              const a=__PAIR__;
              a.st.origin=a.st.solar=i===1||i===4;
              a.scenario(i===5?1:0);
              const c=a.setT(t),out=[];
              if(i===0){
               for(const p of [c.project(c.c0),c.project(c.c1)])
                if(p[0]<.08*innerWidth||p[0]>.92*innerWidth||p[1]<.12*innerHeight||p[1]>.62*innerHeight)out.push('nucleus');
              }
              let els=[...document.querySelectorAll('.brand,#routes,#full,#hide,#details,.meter div,#extras button,#sunNote,article,#ticks button,.controls button,#clock,#help')].filter(n=>n.offsetWidth);
              const name=e=>e.id||e.textContent.trim().slice(0,6);
              for(let [k,el] of els.entries()){
                const box=el.getBoundingClientRect();
                if(box.left< -3||box.top<0||box.bottom>innerHeight+1||box.right>innerWidth+3)out.push(name(el)+' cropped');
                for(let other of els.slice(k+1)){
                  const b=other.getBoundingClientRect();
                  if(Math.min(b.right,box.right)-Math.max(b.left,box.left)>3&&Math.min(b.bottom,box.bottom)-Math.max(b.top,box.top)>3)
                    out.push(name(el)+' / '+name(other));
                }
              }
              if(a.gl.getError())out.push('WebGL');
              return out;
            }""", [index, pos])
            if result:
                layout_errors.append((w, h, pos, result))
            if index in (0, 1, 3) and w in (320, 390, 668, 844, 1280):
                shot(p, f"w{w}-{index}")
    print("Layout", layout_errors, "errors", errors)
    p.close()
    browser.close()
    assert not layout_errors and not errors
