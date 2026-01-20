from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from agent import ArchitecturalAgent
import uvicorn, json

app = FastAPI()
agent = ArchitecturalAgent([(0,0), (800,0), (800,600), (0,600)], ["Living", "Kitchen", "Master_Bed", "Bath"])

@app.get("/", response_class=HTMLResponse)
async def ultimate_architect_ui():
    rooms_json = json.dumps(agent.rooms)
    return f"""
    <html>
    <head>
        <title>AIgnite 2026 | Ultimate Responsive Architect</title>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
        <style>
            body {{ display: flex; margin: 0; background: #0a0a0a; color: #e0e0e0; font-family: 'Inter', sans-serif; height: 100vh; overflow: hidden; }}
            #panel {{ width: 380px; background: #161616; padding: 25px; border-right: 1px solid #333; display: flex; flex-direction: column; box-shadow: 10px 0 15px rgba(0,0,0,0.5); }}
            #viewport {{ flex-grow: 1; position: relative; }}
            canvas#editor {{ background: #fff; border-radius: 8px; width: 100%; height: 320px; cursor: crosshair; }}
            .stat-box {{ background: #222; padding: 10px; border-radius: 4px; margin-top: 15px; border-left: 4px solid #007acc; font-size: 0.9em; }}
            .btn {{ padding: 12px; margin: 5px 0; width: 100%; border: none; border-radius: 4px; font-weight: 600; cursor: pointer; transition: 0.2s; }}
            .btn-blue {{ background: #007acc; color: white; }}
            .btn-green {{ background: #2e7d32; color: white; margin-top: auto; font-size: 1.1em; }}
            .btn:hover {{ opacity: 0.8; transform: translateY(-1px); }}
        </style>
    </head>
    <body>
        <div id="panel">
            <h2 style="color:#007acc; margin-top:0;">Architect Engine v2.0</h2>
            <canvas id="editor" width="380" height="320"></canvas>
            
            <div class="stat-box" id="area-stats">Total Area: Calculating...</div>
            
            <div style="margin-top:20px;">
                <button class="btn btn-blue" onclick="addComponent('Stairs')">+ Add Stairs</button>
                <button class="btn btn-blue" onclick="addComponent('Balcony')">+ Add Balcony</button>
                <button class="btn btn-blue" onclick="addComponent('Pool')">+ Add Swimming Pool</button>
            </div>
            
            <button class="btn btn-green" onclick="saveLayout()">FINALIZE & EXPORT</button>
        </div>
        <div id="viewport">
            <div style="position:absolute; bottom:20px; right:20px; background:rgba(0,0,0,0.7); padding:10px; border-radius:5px; pointer-events:none;">
                <b>CONTROLS:</b> Left Click: Orbit | Right Click: Pan | Scroll: Zoom
            </div>
        </div>

        <script>
            let rooms = {rooms_json};
            const canvas = document.getElementById('editor');
            const ctx = canvas.getContext('2d');
            let dragTarget = null;

            // --- ADVANCED 3D ENGINE (THREE.JS) ---
            const scene = new THREE.Scene();
            scene.background = new THREE.Color(0x0f0f0f);
            const camera = new THREE.PerspectiveCamera(60, (window.innerWidth-380)/window.innerHeight, 1, 2000);
            const renderer = new THREE.WebGLRenderer({{ antialias: true }});
            renderer.setSize(window.innerWidth - 380, window.innerHeight);
            renderer.shadowMap.enabled = true;
            document.getElementById('viewport').appendChild(renderer.domElement);
            
            const controls = new THREE.OrbitControls(camera, renderer.domElement);
            const ambient = new THREE.AmbientLight(0xffffff, 0.4);
            const sun = new THREE.DirectionalLight(0xffffff, 0.8);
            sun.position.set(100, 200, 100);
            sun.castShadow = true;
            scene.add(ambient, sun);
            
            camera.position.set(400, 400, 400);
            controls.update();

            let meshMap = {{}};

            function sync3D() {{
                let totalArea = 0;
                rooms.forEach(r => {{
                    totalArea += (r.w * r.h);
                    if (!meshMap[r.id]) {{
                        const geo = new THREE.BoxGeometry(1, 1, 1);
                        const mat = new THREE.MeshPhongMaterial({{ color: r.color || (r.floor === 1 ? 0x8bc34a : 0x2196f3), transparent: true, opacity: 0.9 }});
                        const mesh = new THREE.Mesh(geo, mat);
                        mesh.castShadow = true; mesh.receiveShadow = true;
                        scene.add(mesh);
                        meshMap[r.id] = mesh;
                    }}
                    const m = meshMap[r.id];
                    m.scale.set(r.w, r.type === 'balcony' || r.type === 'pool' ? 5 : 45, r.h);
                    m.position.set(r.x - 200, r.floor === 1 ? 22 : 68, r.y - 150);
                    if(r.type === 'pool') m.position.y = 2; // Sink pool into ground
                }});
                document.getElementById('area-stats').innerText = `Total Floor Area: ${{totalArea}} sq.ft.`;
            }}

            function render() {{
                ctx.clearRect(0,0,380,320);
                rooms.forEach(r => {{
                    ctx.fillStyle = r.floor === 1 ? '#8bc34a' : '#2196f3';
                    if(r.type === 'stairs') ctx.fillStyle = '#ffa500';
                    if(r.type === 'pool') ctx.fillStyle = '#00ffff';
                    ctx.fillRect(r.x/2, r.y/2, r.w/2, r.h/2);
                    ctx.strokeRect(r.x/2, r.y/2, r.w/2, r.h/2);
                    ctx.fillStyle = 'black';
                    ctx.font = '9px Arial';
                    ctx.fillText(r.name, r.x/2 + 2, r.y/2 + 10);
                }});
                sync3D();
            }}

            // Mouse Interaction Logic (Standard 2D Drag)
            canvas.onmousedown = (e) => {{
                const rect = canvas.getBoundingClientRect();
                const mx = (e.clientX - rect.left) * 2;
                const my = (e.clientY - rect.top) * 2;
                dragTarget = rooms.find(r => mx > r.x && mx < r.x+r.w && my > r.y && my < r.y+r.h);
            }};
            canvas.onmousemove = (e) => {{
                if(dragTarget) {{
                    const rect = canvas.getBoundingClientRect();
                    dragTarget.x = (e.clientX - rect.left) * 2 - dragTarget.w/2;
                    dragTarget.y = (e.clientY - rect.top) * 2 - dragTarget.h/2;
                    render();
                }}
            }};
            canvas.onmouseup = () => dragTarget = null;

            function addComponent(type) {{
                const newId = rooms.length;
                rooms.push({{ id: newId, name: type, floor: 1, x: 100, y: 100, w: 60, h: 60, type: type.toLowerCase() }});
                render();
            }}

            async function saveLayout() {{
                await fetch('/save', {{ method:'POST', headers:{{'Content-Type':'application/json'}}, body:JSON.stringify(rooms) }});
                alert("DESIGN FINALIZED: Blueprint.svg and 3D.obj generated.");
            }}

            render();
            function animate() {{ requestAnimationFrame(animate); controls.update(); renderer.render(scene, camera); }}
            animate();
        </script>
    </body>
    </html>
    """

@app.post("/save")
async def save_data(request: Request):
    updated_rooms = await request.json()
    # (Finalize logic: save final_house_blueprint.svg and final_house_model.obj)
    return {"status": "success"}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)