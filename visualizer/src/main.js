
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import './style.css';

const container = document.getElementById('scene-container');

if (!container) {
    throw new Error('Scene container not found.');
}

// ==========================================
// PROJECT GENESIS — 3D URBAN ENVIRONMENT
// ==========================================

const scene = new THREE.Scene();
scene.background = new THREE.Color('#a9c3d5');
scene.fog = new THREE.Fog('#a9c3d5', 55, 125);

const camera = new THREE.PerspectiveCamera(
    45,
    container.clientWidth / container.clientHeight,
    0.1,
    300
);

const initialCameraPosition = new THREE.Vector3(25, 22, 30);
camera.position.copy(initialCameraPosition);

// ==========================================
// PROJECT GENESIS — PYTHON SENSOR CAMERA
// ==========================================

const sensorCamera = new THREE.PerspectiveCamera(
    60,
    16 / 9,
    0.1,
    1000
);

const sensorCameraHelper = new THREE.CameraHelper(sensorCamera);
sensorCameraHelper.visible = false;
scene.add(sensorCameraHelper);

const renderer = new THREE.WebGLRenderer({
    antialias: true,
    powerPreference: 'high-performance'
});

renderer.setSize(container.clientWidth, container.clientHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;

container.appendChild(renderer.domElement);

// ==========================================
// CAMERA CONTROLS
// ==========================================

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(2, 0, 1);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.maxPolarAngle = Math.PI / 2.05;
controls.minDistance = 7;
controls.maxDistance = 85;
controls.update();

// ==========================================
// LIGHTING
// ==========================================

scene.add(
    new THREE.HemisphereLight('#e5f2ff', '#59634f', 2)
);

const sunlight = new THREE.DirectionalLight('#fff1d4', 3);
sunlight.position.set(-15, 30, 15);
sunlight.castShadow = true;
sunlight.shadow.mapSize.set(2048, 2048);
sunlight.shadow.camera.left = -35;
sunlight.shadow.camera.right = 35;
sunlight.shadow.camera.top = 35;
sunlight.shadow.camera.bottom = -35;
scene.add(sunlight);

// ==========================================
// MATERIALS
// ==========================================

const groundMaterial = new THREE.MeshStandardMaterial({
    color: '#81917d',
    roughness: 1
});

const roadMaterial = new THREE.MeshStandardMaterial({
    color: '#303b48',
    roughness: 0.95
});

const darkMaterial = new THREE.MeshStandardMaterial({
    color: '#172637',
    roughness: 0.65
});

const carMaterial = new THREE.MeshStandardMaterial({
    color: '#147b77',
    metalness: 0.35,
    roughness: 0.35
});

const glassMaterial = new THREE.MeshStandardMaterial({
    color: '#477187',
    metalness: 0.25,
    roughness: 0.3
});

// ==========================================
// GROUND
// ==========================================

const ground = new THREE.Mesh(
    new THREE.PlaneGeometry(120, 100),
    groundMaterial
);

ground.rotation.x = -Math.PI / 2;
ground.position.y = -0.08;
ground.receiveShadow = true;
scene.add(ground);

// ==========================================
// ROAD
// ==========================================

const road = new THREE.Mesh(
    new THREE.BoxGeometry(38, 0.12, 8),
    roadMaterial
);

road.position.set(0, 0, 0);
road.receiveShadow = true;
scene.add(road);

function createRoadLine(x, z, length, width, color) {
    const line = new THREE.Mesh(
        new THREE.BoxGeometry(length, 0.025, width),
        new THREE.MeshStandardMaterial({ color })
    );

    line.position.set(x, 0.075, z);
    scene.add(line);
}

createRoadLine(0, 3.65, 38, 0.12, '#e9e2c6');
createRoadLine(0, -3.65, 38, 0.12, '#e9e2c6');

for (let x = -17; x < 18; x += 5) {
    createRoadLine(x, 0, 2.5, 0.12, '#e8dca9');
}

// ==========================================
// SIDEWALKS AND CURBS
// ==========================================

const sidewalkMaterial = new THREE.MeshStandardMaterial({
    color: '#b9b6a8',
    roughness: 1
});

const curbMaterial = new THREE.MeshStandardMaterial({
    color: '#777e80',
    roughness: 1
});

function createSidewalk(z) {
    const sidewalk = new THREE.Mesh(
        new THREE.BoxGeometry(38, 0.18, 1.6),
        sidewalkMaterial
    );

    sidewalk.position.set(0, 0.04, z);
    sidewalk.receiveShadow = true;
    scene.add(sidewalk);

    const curb = new THREE.Mesh(
        new THREE.BoxGeometry(38, 0.28, 0.18),
        curbMaterial
    );

    curb.position.set(0, 0.12, z > 0 ? z - 0.85 : z + 0.85);
    curb.castShadow = true;
    scene.add(curb);
}

createSidewalk(4.9);
createSidewalk(-4.9);

// ==========================================
// PEDESTRIAN CROSSING
// ==========================================

const crossingMaterial = new THREE.MeshStandardMaterial({
    color: '#f4f2e9',
    roughness: 0.8
});

for (let z = -3.2; z <= 3.2; z += 0.85) {
    const stripe = new THREE.Mesh(
        new THREE.BoxGeometry(0.38, 0.035, 0.58),
        crossingMaterial
    );

    stripe.position.set(-11, 0.09, z);
    scene.add(stripe);
}

// ==========================================
// BUILDING GENERATOR
// ==========================================

function createUrbanBuilding(x, z, width, height, depth, color) {
    const group = new THREE.Group();

    const wallMaterial = new THREE.MeshStandardMaterial({
        color,
        roughness: 0.9
    });

    const building = new THREE.Mesh(
        new THREE.BoxGeometry(width, height, depth),
        wallMaterial
    );

    building.position.y = height / 2;
    building.castShadow = true;
    building.receiveShadow = true;
    group.add(building);

    const roof = new THREE.Mesh(
        new THREE.BoxGeometry(width + 0.25, 0.2, depth + 0.25),
        darkMaterial
    );

    roof.position.y = height + 0.1;
    roof.castShadow = true;
    group.add(roof);

    for (let y = 1.5; y < height - 0.5; y += 2) {
        for (let wx = -width / 2 + 1; wx < width / 2; wx += 1.7) {
            const windowMesh = new THREE.Mesh(
                new THREE.BoxGeometry(0.85, 1, 0.06),
                glassMaterial
            );

            windowMesh.position.set(wx, y, depth / 2 + 0.035);
            group.add(windowMesh);
        }
    }

    const door = new THREE.Mesh(
        new THREE.BoxGeometry(1, 2, 0.08),
        darkMaterial
    );

    door.position.set(0, 1, depth / 2 + 0.06);
    group.add(door);

    group.position.set(x, 0, z);
    scene.add(group);

    return group;
}

// ==========================================
// SURROUNDING BUILDINGS
// ==========================================

createUrbanBuilding(-16, 11, 5, 8, 5, '#c6ad8e');
createUrbanBuilding(-8, 11, 6, 10, 5, '#d1c3a7');
createUrbanBuilding(1, 11, 5, 7, 5, '#b8a58c');
createUrbanBuilding(10, 11, 6, 9, 5, '#d4c5a6');
createUrbanBuilding(18, 11, 5, 6, 5, '#c3b49d');

// ==========================================
// VEHICLE GENERATOR
// ==========================================

function createVehicle(x, z) {
    const group = new THREE.Group();

    const body = new THREE.Mesh(
        new THREE.BoxGeometry(3.2, 0.85, 1.55),
        carMaterial
    );

    body.position.y = 0.85;
    body.castShadow = true;
    group.add(body);

    const cabin = new THREE.Mesh(
        new THREE.BoxGeometry(1.65, 0.8, 1.3),
        new THREE.MeshStandardMaterial({
            color: '#9bbac5',
            metalness: 0.5,
            roughness: 0.2
        })
    );

    cabin.position.set(-0.1, 1.55, 0);
    cabin.castShadow = true;
    group.add(cabin);

    const wheelMaterial = new THREE.MeshStandardMaterial({
        color: '#15191e',
        roughness: 1
    });

    for (const xPosition of [-1, 1]) {
        for (const zPosition of [-0.83, 0.83]) {
            const wheel = new THREE.Mesh(
                new THREE.CylinderGeometry(0.38, 0.38, 0.22, 20),
                wheelMaterial
            );

            wheel.rotation.x = Math.PI / 2;
            wheel.position.set(xPosition, 0.4, zPosition);
            wheel.castShadow = true;
            group.add(wheel);
        }
    }

    const headlightMaterial = new THREE.MeshStandardMaterial({
        color: '#fff4ce',
        emissive: '#e9c76a',
        emissiveIntensity: 0.6
    });

    for (const zPosition of [-0.48, 0.48]) {
        const light = new THREE.Mesh(
            new THREE.BoxGeometry(0.08, 0.2, 0.25),
            headlightMaterial
        );

        light.position.set(1.62, 0.95, zPosition);
        group.add(light);
    }

    group.position.set(x, 0, z);
    scene.add(group);

    return group;
}

// ==========================================
// TREES
// ==========================================

function createTree(x, z, scale = 1) {
    const tree = new THREE.Group();

    const trunk = new THREE.Mesh(
        new THREE.CylinderGeometry(0.18, 0.25, 2, 10),
        new THREE.MeshStandardMaterial({ color: '#61452e' })
    );

    trunk.position.y = 1;
    trunk.castShadow = true;
    tree.add(trunk);

    const leaves = new THREE.Mesh(
        new THREE.SphereGeometry(1.35, 14, 12),
        new THREE.MeshStandardMaterial({
            color: '#486f4d',
            roughness: 1
        })
    );

    leaves.position.y = 2.7;
    leaves.scale.set(1, 1.1, 1);
    leaves.castShadow = true;
    tree.add(leaves);

    tree.position.set(x, 0, z);
    tree.scale.setScalar(scale);
    scene.add(tree);
}

createTree(-9, -7);
createTree(-5, -8);
createTree(16, -9);
createTree(17, 7);

createTree(-16, 6.5, 1.1);
createTree(-8, 6.5);
createTree(1, 6.5, 1.1);
createTree(10, 6.5);
createTree(18, 6.5, 1.1);

// ==========================================
// STREETLIGHT GENERATOR
// ==========================================

function createRoadsideLight(x, z) {
    const group = new THREE.Group();

    const pole = new THREE.Mesh(
        new THREE.CylinderGeometry(0.07, 0.1, 5, 12),
        darkMaterial
    );

    pole.position.y = 2.5;
    pole.castShadow = true;
    group.add(pole);

    const arm = new THREE.Mesh(
        new THREE.BoxGeometry(1.1, 0.09, 0.09),
        darkMaterial
    );

    arm.position.set(0.4, 4.85, 0);
    group.add(arm);

    const lamp = new THREE.Mesh(
        new THREE.SphereGeometry(0.2, 12, 12),
        new THREE.MeshStandardMaterial({
            color: '#fff0bd',
            emissive: '#f5cb75',
            emissiveIntensity: 0.8
        })
    );

    lamp.position.set(0.85, 4.7, 0);
    group.add(lamp);

    group.position.set(x, 0, z);
    scene.add(group);

    return group;
}

createRoadsideLight(-16, -5.4);
createRoadsideLight(-7, -5.4);
createRoadsideLight(3, -5.4);
createRoadsideLight(13, -5.4);

// ==========================================
// ENVIRONMENT DETAILS — BENCHES
// ==========================================

function createBench(x, z) {
    const bench = new THREE.Group();

    const woodMaterial = new THREE.MeshStandardMaterial({
        color: '#806044',
        roughness: 0.9
    });

    const seat = new THREE.Mesh(
        new THREE.BoxGeometry(1.8, 0.12, 0.55),
        woodMaterial
    );

    seat.position.y = 0.65;
    bench.add(seat);

    const back = new THREE.Mesh(
        new THREE.BoxGeometry(1.8, 0.65, 0.12),
        woodMaterial
    );

    back.position.set(0, 1, -0.2);
    bench.add(back);

    for (const px of [-0.65, 0.65]) {
        const leg = new THREE.Mesh(
            new THREE.BoxGeometry(0.12, 0.65, 0.12),
            darkMaterial
        );

        leg.position.set(px, 0.32, 0);
        bench.add(leg);
    }

    bench.position.set(x, 0, z);
    scene.add(bench);
}

createBench(-14, 5);
createBench(7, 5);

// ==========================================
// PROJECT GENESIS — PYTHON JSON LOADER
// ==========================================

async function loadPythonScenario() {
    try {
        console.log('Loading Python-generated scenario...');

        const response = await fetch('/scenario.json');

        if (!response.ok) {
            throw new Error(
                `Could not load scenario.json. HTTP ${response.status}`
            );
        }

        const data = await response.json();

        if (!data.scenario || !Array.isArray(data.scenario.objects)) {
            throw new Error('Invalid scenario JSON structure.');
        }

        const scenario = data.scenario;

        console.log('SCENARIO NAME:', scenario.name);
        console.log('SCENARIO DESCRIPTION:', scenario.description);
        console.log('OBJECT COUNT:', scenario.object_count);

        function convertPosition(position) {
            return {
                x: position.x,
                y: position.z,
                z: -position.y
            };
        }

        let loadedObjects = 0;

        for (const object of scenario.objects) {
            const position = convertPosition(object.position);

            console.log(
                `Creating ${object.name} (${object.type})`,
                position
            );

            switch (object.type) {
                case 'road':
                    break;

                case 'building':
                    createUrbanBuilding(
                        position.x,
                        position.z,
                        5,
                        6,
                        5,
                        '#d1b99a'
                    );

                    loadedObjects++;
                    break;

                case 'vehicle':
                    createVehicle(position.x, position.z);
                    loadedObjects++;
                    break;

                case 'street_lamp':
                    createRoadsideLight(position.x, position.z);
                    loadedObjects++;
                    break;

                default:
                    console.warn(
                        `Unknown object type: ${object.type}`
                    );
            }
        }

        console.log('====================================');
        console.log('PROJECT GENESIS SCENARIO LOADED');
        console.log('Scenario:', scenario.name);
        console.log('Objects in JSON:', scenario.object_count);
        console.log('Rendered objects:', loadedObjects);
        console.log('====================================');

    } catch (error) {
        console.error('SCENARIO LOADING FAILED:', error);
    }
}

// ==========================================
// PROJECT GENESIS — PYTHON CAMERA LOADER
// ==========================================

async function loadPythonCamera() {
    try {
        console.log('Loading Python camera configuration...');

        const response = await fetch('/camera_config.json');

        if (!response.ok) {
            throw new Error(
                `Could not load camera_config.json. HTTP ${response.status}`
            );
        }

        const data = await response.json();

        if (
            !data.camera ||
            !data.camera.position ||
            !data.camera.rotation ||
            !data.camera.resolution
        ) {
            throw new Error('Invalid camera configuration structure.');
        }

        const config = data.camera;

        if (!config.enabled) {
            console.warn('Python sensor camera is disabled.');
            return;
        }

        const { position, rotation, resolution } = config;

        if (
            !Number.isFinite(position.x) ||
            !Number.isFinite(position.y) ||
            !Number.isFinite(position.z) ||
            !Number.isFinite(rotation.x) ||
            !Number.isFinite(rotation.y) ||
            !Number.isFinite(rotation.z) ||
            !Number.isFinite(config.field_of_view) ||
            !Number.isFinite(config.near_clip) ||
            !Number.isFinite(config.far_clip) ||
            !Number.isFinite(resolution.width) ||
            !Number.isFinite(resolution.height) ||
            resolution.width <= 0 ||
            resolution.height <= 0
        ) {
            throw new Error(
                'Camera configuration contains invalid numeric values.'
            );
        }

        // Convert Python Z-up coordinates to Three.js Y-up coordinates.
        sensorCamera.position.set(
            position.x,
            position.z,
            -position.y
        );

        // Rotation values are treated as radians.
        sensorCamera.rotation.order = 'XYZ';
        sensorCamera.rotation.set(
            rotation.x,
            rotation.z,
            -rotation.y
        );

        sensorCamera.fov = config.field_of_view;
        sensorCamera.aspect = resolution.width / resolution.height;
        sensorCamera.near = config.near_clip;
        sensorCamera.far = config.far_clip;

        sensorCamera.updateProjectionMatrix();
        sensorCamera.updateMatrixWorld(true);

        sensorCameraHelper.update();
        sensorCameraHelper.visible = true;

        console.log('====================================');
        console.log('PYTHON SENSOR CAMERA LOADED');
        console.log('Camera:', config.name);
        console.log('Position:', sensorCamera.position);
        console.log('Resolution:', resolution);
        console.log('Field of view:', config.field_of_view);
        console.log('====================================');

    } catch (error) {
        console.error('CAMERA CONFIGURATION FAILED:', error);
    }
}

// ==========================================
// CAMERA RESET
// ==========================================

document.getElementById('reset-camera').addEventListener('click', () => {
    camera.position.copy(initialCameraPosition);
    controls.target.set(2, 0, 1);
    controls.update();
});

// ==========================================
// RESPONSIVE VIEWPORT
// ==========================================

window.addEventListener('resize', () => {
    const width = container.clientWidth;
    const height = container.clientHeight;

    if (!width || !height) return;

    camera.aspect = width / height;
    camera.updateProjectionMatrix();

    renderer.setSize(width, height);
});

// ==========================================
// RENDER LOOP
// ==========================================

function animate() {
    requestAnimationFrame(animate);
    controls.update();
    renderer.render(scene, camera);
}

animate();

// Load Python-generated simulation data after the 3D environment is ready.
loadPythonScenario();
loadPythonCamera();
