import React, { useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Float, MeshDistortMaterial } from '@react-three/drei'
import { ShaderGradientCanvas, ShaderGradient } from '@shadergradient/react'
import { LiquidMetal } from '@paper-design/shaders-react'

const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches

// Our own mark (no third-party logo): a rounded spark.
const logo = 'data:image/svg+xml;utf8,' + encodeURIComponent(
  '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><path fill="black" d="M100 8c8 46 20 64 92 92-72 28-84 46-92 92-8-46-20-64-92-92 72-28 84-46 92-92z"/></svg>')

function Caption({ n, title, text, lib, license, install }) {
  return (
    <div className="cap">
      <h2>{n}. {title}</h2>
      <p>{text}</p>
      <span className="tag">Library: <b>{lib}</b></span>
      <span className="tag">License: {license}</span>
      <p>Install: <code>{install}</code></p>
    </div>
  )
}

function Knot() {
  const m = useRef()
  useFrame((_, d) => { if (!still && m.current) { m.current.rotation.x += d * 0.25; m.current.rotation.y += d * 0.35 } })
  return (
    <mesh ref={m}>
      <torusKnotGeometry args={[1, 0.32, 220, 32]} />
      <meshStandardMaterial color="#ff7a59" metalness={0.6} roughness={0.25} />
    </mesh>
  )
}

function Fiber() {
  return (
    <Canvas dpr={[1, 1.75]} camera={{ position: [0, 0, 6], fov: 45 }} frameloop={still ? 'demand' : 'always'}>
      <color attach="background" args={['#101018']} />
      <ambientLight intensity={0.4} />
      <directionalLight position={[3, 4, 5]} intensity={2.2} />
      <pointLight position={[-4, -2, 2]} color="#4facfe" intensity={30} />
      <Knot />
      <Float speed={still ? 0 : 2} floatIntensity={1.5}>
        <mesh position={[2.6, 1.2, -1]}>
          <icosahedronGeometry args={[0.6, 8]} />
          <MeshDistortMaterial color="#8be9fd" distort={0.45} speed={still ? 0 : 2} />
        </mesh>
      </Float>
      <OrbitControls enableZoom={false} enablePan={false} />
    </Canvas>
  )
}

function Glass() {
  const row = useRef()
  const [note, setNote] = useState('Tap a glass button')
  useEffect(() => {
    const G = window.GlassButton
    if (!G || !row.current) return
    const make = (text, type) => new G({ text, size: '30', type, onClick: t => setNote('You tapped: ' + t) })
    const t = setTimeout(() => {
      ;[make('Play', 'pill'), make('Hi', 'circle'), make('Glass', 'rounded')].forEach(b => row.current.appendChild(b.element))
    }, 400)
    return () => clearTimeout(t)
  }, [])
  return (
    <section className="frame" id="glass">
      <div className="stripes" />
      <div className="word">glass</div>
      <div id="glassRow" ref={row} />
      <div className="hint">{note}</div>
    </section>
  )
}

const only = location.hash.slice(1)
const on = k => !only || only === k
function App() {
  return (
    <>
      {on('sg') && <section className="frame">
        <ShaderGradientCanvas className="fill" pixelDensity={1.25} fov={45} style={{ position: 'absolute', inset: 0 }}>
          <ShaderGradient type="waterPlane" animate={still ? 'off' : 'on'} uSpeed={0.25} uStrength={3} uDensity={1.4}
            color1="#ff5f6d" color2="#ffc371" color3="#4f46e5" cDistance={3.6} cPolarAngle={90} cAzimuthAngle={180}
            positionX={0} positionY={0} positionZ={0} rotationX={50} rotationY={0} rotationZ={-60} grain="on" lightType="3d" brightness={1.2} />
        </ShaderGradientCanvas>
        <div className="over"><h1>Four web effects, running live</h1><p>Every frame on this page is the real library, not a video.</p></div>
      </section>}
      <Caption n={1} title="Shader Gradient" lib="@shadergradient/react (ruucm/shadergradient)" license="MIT"
        text="Moving 3D gradient backgrounds. Tune the look at shadergradient.co/customize, copy the URL, paste it into the component."
        install="npm i @shadergradient/react @react-three/fiber three three-stdlib camera-controls" />

      {on('r3f') && <section className="frame"><Fiber /><div className="hint">Drag to spin</div></section>}
      <Caption n={2} title="React Three Fiber" lib="@react-three/fiber (pmndrs)" license="MIT"
        text="Three.js written as React components. The engine under Shader Gradient and most 3D product pages; add @react-three/drei for ready-made helpers."
        install="npm i three @react-three/fiber @react-three/drei" />

      {on('glass') && <Glass />}
      <Caption n={3} title="Liquid Glass" lib="liquid-glass-js (dashersw)" license="MIT"
        text="Apple-style glass buttons that bend what's behind them. Not on npm: copy container.js and button.js, plus html2canvas. Best over static backgrounds; it photographs the page once, so it can't see moving canvases."
        install="copy container.js + button.js, load html2canvas 1.4.1" />

      {on('lm') && <section className="frame">
        <LiquidMetal className="fill" image={logo} colorBack="#0b0b0f" colorTint="#ffffff" shape="none" repetition={4}
          softness={0.45} shiftRed={0.3} shiftBlue={0.3} distortion={0.1} contour={1} angle={70} speed={still ? 0 : 1} scale={0.6} fit="contain"
          style={{ position: 'absolute', inset: 0 }} />
        <div className="over"><p>Our own spark mark, in liquid metal</p></div>
      </section>}
      <Caption n={4} title="Liquid Logo" lib="@paper-design/shaders-react LiquidMetal (same effect as paper-design/liquid-logo)" license="Apache-2.0 (the liquid-logo app itself is PolyForm Shield)"
        text="Turns a logo into flowing chrome. Quick version with no code: liquid.paper.design. Only use logos you own or a client gave you."
        install="npm i @paper-design/shaders-react" />
      <footer>Built from the four repos in the reel, checked 4 Dec 2026. Libraries keep their own licenses.</footer>
    </>
  )
}

createRoot(document.getElementById('root')).render(<App />)
