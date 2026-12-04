import React, { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { ShaderGradientCanvas, ShaderGradient } from '@shadergradient/react'

const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches
const TASKS = [
  { text: 'Collect 50 coins', got: 50, target: 50, reward: 150 },
  { text: 'Defeat 15 enemies', got: 11, target: 15, reward: 200 },
  { text: 'Play for 10 minutes', got: 6, target: 10, reward: 100 },
]
const FEATS = [
  ['One line per task', 'Call DailyStreaks.track(player, "collect", 1) wherever something happens. Progress is queued until the player\'s data loads.'],
  ['Streaks that pay', 'Finish all three tasks and the streak grows. Every 5th day in a row pays a milestone bonus (both numbers are yours to set).'],
  ['Panel included', 'A ready-made panel built in code: countdown, streak, progress bars and pop-ups. Works with touch, mouse and keyboard, and gamepad.'],
  ['Saves safely', 'DataStores with retries, autosave every 2 minutes, save on leave and shutdown. A failed load never overwrites good data.'],
  ['Server-checked', 'Progress only comes from your server code. The client can only ask to refresh the panel, once a second at most.'],
  ['One settings file', 'Tasks, rewards, reset hour, level gates and colours all live in Config.luau. Signals let you give items or XP instead of coins.'],
]

function Panel() {
  const [p, setP] = useState(still ? 1 : 0)
  useEffect(() => { if (!still) { const t = setTimeout(() => setP(1), 300); return () => clearTimeout(t) } }, [])
  return (
    <div className="ui" aria-label="Example of the in-game panel">
      <div className="uihead"><h3>Daily tasks</h3><span className="small">New tasks in 06:42:10</span></div>
      {TASKS.map(t => (
        <div key={t.text} className={'task' + (t.got >= t.target ? ' done' : '')}>
          <div className="t"><span>{t.text}</span><span className="r">+{t.reward}</span></div>
          <div className="bar"><i style={{ width: (p * 100 * t.got / t.target) + '%' }} /></div>
          <div className="small">{t.got} / {t.target}</div>
        </div>
      ))}
      <div className="uihead" style={{ marginTop: 16, marginBottom: 0 }}><b>Streak: 4 days</b><span className="small">Day 5 bonus +1000</span></div>
      <div className="streak">{[1, 2, 3, 4, 5, 6, 7].map(d => <div key={d} className={'day' + (d <= 4 ? ' on' : '') + (d === 5 ? ' ms' : '')}>{d}</div>)}</div>
    </div>
  )
}

const CODE = `<span class="c">-- anywhere in your server code</span>
DailyStreaks.<span class="k">track</span>(player, <span class="s">"collect"</span>, 1)

<span class="c">-- give your own rewards instead of coins</span>
DailyStreaks.AllCompleted:<span class="k">Connect</span>(<span class="k">function</span>(player, streak, isMilestone)
  <span class="c">-- isMilestone is true every 5th day in a row</span>
<span class="k">end</span>)`
const PLAIN = 'DailyStreaks.track(player, "collect", 1)'

function App() {
  const [copied, setCopied] = useState('Copy')
  const copy = async () => { try { await navigator.clipboard.writeText(PLAIN); setCopied('Copied') } catch { setCopied('Select and copy') } }
  return (
    <>
      <section className="hero band">
        <ShaderGradientCanvas className="fill" pixelDensity={1.25} fov={45} style={{ position: 'absolute', inset: 0 }}>
          <ShaderGradient type="waterPlane" animate={still ? 'off' : 'on'} uSpeed={0.18} uStrength={2.4} uDensity={1.2}
            color1="#1c202c" color2="#5ac878" color3="#ffc440" cDistance={3.8} cPolarAngle={90} cAzimuthAngle={180}
            positionX={0} positionY={0} positionZ={0} rotationX={50} rotationY={0} rotationZ={-60} grain="on" lightType="3d" brightness={1.0} />
        </ShaderGradientCanvas>
        <div className="wrap">
          <div>
            <h1>Give players a reason to come back tomorrow</h1>
            <p className="lede">Daily tasks, rewards and login streaks for your Roblox game. Drop in the Luau source, add one line per task.</p>
            <div className="price"><a className="btn" href="#buy">Get the kit · $9.99</a><span className="small" style={{ color: '#fff' }}>Luau source, README, example, licence</span></div>
          </div>
          <Panel />
        </div>
      </section>

      <section className="band"><div className="wrap">
        <h2>What it does</h2>
        <div className="feats">{FEATS.map(([h, t]) => <div className="feat" key={h}><h3>{h}</h3><p>{t}</p></div>)}</div>
      </div></section>

      <section className="band"><div className="wrap two">
        <div>
          <h2>Hook it up in minutes</h2>
          <button className="copy" onClick={copy}>{copied}</button>
          <pre dangerouslySetInnerHTML={{ __html: CODE }} />
        </div>
        <div>
          <h2>Good to know</h2>
          <ul className="plain">
            <li><b>Code only.</b> No 3D models or images; it drops into an experience you already have.</li>
            <li><b>Rojo or plain Studio.</b> A Rojo project is included, plus step-by-step install for Studio.</li>
            <li><b>English text.</b> Every string is editable in Config.luau and the client script.</li>
            <li><b>Saving limit.</b> No session locking: a player who hops servers within seconds could lose up to 2 minutes of task progress.</li>
            <li><b>Made with AI.</b> An AI agent wrote the code and a human reviews it; listed as "AI Generated" on itch.io.</li>
            <li><b>Licence.</b> Use it in any number of your games, including paid ones. Don't resell or share the files.</li>
          </ul>
        </div>
      </div></section>

      <section className="band buy" id="buy"><div className="wrap">
        <h2>Daily Streaks Kit · $9.99</h2>
        <p>Coming soon to Gumroad and itch.io.</p>
        <span className="small">Preview page, not live yet.</span>
      </div></section>
    </>
  )
}

createRoot(document.getElementById('root')).render(<App />)
