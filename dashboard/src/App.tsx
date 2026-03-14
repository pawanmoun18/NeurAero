import { useState, useEffect, useRef } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, Grid, Environment, Float, PerspectiveCamera, Text } from '@react-three/drei'
import * as THREE from 'three'
import { Battery, Zap, Navigation, Wind, Bomb, MessageCircle } from 'lucide-react'

// --- 3D Components ---

function Drone({ position, heading }: { position: [number, number, number], heading: number }) {
  const meshRef = useRef<THREE.Group>(null)

  useFrame(() => {
    if (meshRef.current) {
      const targetRotation = -heading * (Math.PI / 180)
      meshRef.current.rotation.y = THREE.MathUtils.lerp(meshRef.current.rotation.y, targetRotation, 0.1)
    }
  })

  return (
    <group position={position} ref={meshRef}>
      <Float speed={2} rotationIntensity={0.5} floatIntensity={0.5}>
        <mesh castShadow>
          <boxGeometry args={[0.6, 0.1, 0.6]} />
          <meshStandardMaterial color="#444" metalness={0.8} roughness={0.2} />
        </mesh>
        <mesh position={[0, 0, 0]}>
          <boxGeometry args={[1, 0.05, 0.05]} />
          <meshStandardMaterial color="#222" />
        </mesh>
        <mesh position={[0, 0, 0]} rotation={[0, Math.PI / 2, 0]}>
          <boxGeometry args={[1, 0.05, 0.05]} />
          <meshStandardMaterial color="#222" />
        </mesh>
        {[[-0.5, 0.1, -0.5], [0.5, 0.1, -0.5], [-0.5, 0.1, 0.5], [0.5, 0.1, 0.5]].map((pos, i) => (
          <mesh key={i} position={pos as [number, number, number]}>
            <cylinderGeometry args={[0.2, 0.2, 0.02, 16]} />
            <meshStandardMaterial color="#00ff00" transparent opacity={0.5} />
          </mesh>
        ))}
        <mesh position={[0, 0, 0.35]}>
          <sphereGeometry args={[0.05]} />
          <meshBasicMaterial color="#ff0000" />
        </mesh>
      </Float>
    </group>
  )
}

function WaypointMarker({ position, index }: { position: [number, number, number], index: number }) {
  return (
    <group position={position}>
      <mesh>
        <sphereGeometry args={[0.3]} />
        <meshStandardMaterial color="orange" emissive="orange" emissiveIntensity={2} />
      </mesh>
      <Text
        position={[0, 0.5, 0]}
        fontSize={0.5}
        color="white"
        anchorX="center"
        anchorY="middle"
      >
        WP {index + 1}
      </Text>
    </group>
  )
}

function ObstacleMarker({ x, y, radius, height }: { x: number, y: number, radius: number, height: number }) {
  return (
    <mesh position={[x, height / 2, -y]}>
      <cylinderGeometry args={[radius, radius, height, 32]} />
      <meshStandardMaterial color="red" transparent opacity={0.3} metalness={0.5} />
    </mesh>
  )
}

// --- Main App ---

export default function App() {
  const [telemetry, setTelemetry] = useState<any>(null)
  const [status, setStatus] = useState<any>(null)
  const [missionData, setMissionData] = useState<any>(null)

  useEffect(() => {
    // 1. Initial Mission Fetch
    fetch('http://localhost:5001/mission')
      .then(res => res.json())
      .then(data => setMissionData(data))
      .catch(e => console.error("Mission Fetch Error:", e))

    // 2. Poll Telemetry
    const interval = setInterval(() => {
      fetch('http://localhost:5001/telemetry')
        .then(res => res.json())
        .then(data => {
          setTelemetry(data.telemetry)
          setStatus(data.status)
        })
        .catch(() => console.log("Waiting for telemetry server..."))
    }, 100)

    return () => clearInterval(interval)
  }, [])

  const dronePos: [number, number, number] = telemetry
    ? [telemetry.position_x, telemetry.altitude, -telemetry.position_y]
    : [0, 0, 0]

  return (
    <>
      {/* HUD */}
      {telemetry && (
        <div className="hud">
          <div className="hud-item" style={{ marginBottom: '15px' }}>
            <span style={{ fontSize: '1.2rem', fontWeight: 'bold' }}>NEURAERO ALPHA</span>
            <span style={{ color: telemetry.is_crashed ? '#ff0000' : '#00ff00', fontSize: '0.8rem' }}>
              {telemetry.is_crashed ? 'CRASHED' : 'LIVE SIM'}
            </span>
          </div>

          <div className="hud-item">
            <span className="hud-label"><Navigation size={14} style={{ display: 'inline', marginRight: 5 }} /> POSITION</span>
            <span className="hud-value">{telemetry.position_x.toFixed(1)}, {telemetry.position_y.toFixed(1)}</span>
          </div>

          <div className="hud-item">
            <span className="hud-label"><Zap size={14} style={{ display: 'inline', marginRight: 5 }} /> ALTITUDE</span>
            <span className="hud-value" style={{ color: '#00ccff' }}>{telemetry.altitude.toFixed(1)}m</span>
          </div>

          <div className="hud-item" style={{ marginTop: '10px' }}>
            <span className="hud-label"><Battery size={14} style={{ display: 'inline', marginRight: 5 }} /> BATTERY</span>
            <span className="hud-value" style={{ color: telemetry.battery > 30 ? '#00ff00' : '#ff3300' }}>
              {telemetry.battery.toFixed(1)}%
            </span>
          </div>
          <div className="battery-bar">
            <div
              className="battery-fill"
              style={{
                width: `${telemetry.battery}%`,
                background: telemetry.battery > 30 ? '#00ff00' : '#ff3300'
              }}
            />
          </div>

          <div className="hud-item" style={{ marginTop: '10px' }}>
            <span className="hud-label">MOTOR HEALTH</span>
            <span className="hud-value">{(telemetry.motor_health * 100).toFixed(0)}%</span>
          </div>

          {/* Thought Bubble / Reasoning */}
          {status && (
            <div style={{ marginTop: '20px', borderTop: '1px solid #333', paddingTop: '15px' }}>
              <div className="hud-label" style={{ marginBottom: '5px' }}>
                <MessageCircle size={14} style={{ display: 'inline', marginRight: 5 }} />
                AGENT THOUGHTS
              </div>
              <div style={{ fontSize: '0.85rem', color: '#fff', fontStyle: 'italic', lineHeight: '1.4' }}>
                "{status.reasoning}"
              </div>
              <div className="hud-item" style={{ marginTop: '10px' }}>
                <span className="hud-label">COMMAND</span>
                <span className="hud-value" style={{ color: '#00ff00' }}>{status.command}</span>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Crash Overlay */}
      {telemetry?.is_crashed && (
        <div style={{
          position: 'absolute',
          top: 0, left: 0, width: '100%', height: '100%',
          background: 'rgba(255,0,0,0.2)',
          display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
          zIndex: 100, pointerEvents: 'none',
          border: '5px solid #ff0000'
        }}>
          <Bomb size={64} color="#ff0000" style={{ marginBottom: '20px' }} />
          <h1 style={{ color: '#ff0000', fontSize: '3rem', margin: 0 }}>COLLISION DETECTED</h1>
          <p style={{ color: '#fff', fontSize: '1.2rem' }}>Drone has crashed into an obstacle.</p>
        </div>
      )}

      {!telemetry && (
        <div className="mission-status" style={{ border: 'none', background: 'none', color: '#888' }}>
          Waiting for simulation to start...
        </div>
      )}

      {/* 3D Scene */}
      <Canvas shadows>
        <PerspectiveCamera makeDefault position={[10, 10, 10]} fov={50} />
        <OrbitControls makeDefault />

        <color attach="background" args={['#050505']} />
        <fog attach="fog" args={['#050505', 10, 50]} />

        <ambientLight intensity={0.5} />
        <pointLight position={[10, 10, 10]} intensity={1} castShadow />

        {/* Environment Decor */}
        <Grid
          infiniteGrid
          sectionSize={5}
          sectionColor="#333"
          cellColor="#111"
          fadeDistance={50}
        />

        {/* Drone */}
        <Drone position={dronePos} heading={telemetry?.heading || 0} />

        {/* Mission Waypoints */}
        {missionData?.mission?.waypoints?.map((wp: any, i: number) => (
          <WaypointMarker key={i} index={i} position={[wp.x, wp.z, -wp.y]} />
        ))}

        {/* Obstacles */}
        {missionData?.environment?.obstacles?.map((obs: any, i: number) => (
          <ObstacleMarker key={i} {...obs} />
        ))}

        {/* Ground */}
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <planeGeometry args={[100, 100]} />
          <meshStandardMaterial color="#0a0a0a" transparent opacity={0.2} />
        </mesh>

        <Environment preset="night" />
      </Canvas>
    </>
  )
}
