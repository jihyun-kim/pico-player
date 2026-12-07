const express = require('express');
const path = require('path');
const http = require('http');
const { Server } = require('socket.io');
const { SerialPort, ReadlineParser } = require('serialport');

const PORT = Number(process.env.PORT) || 3000;
const PICO_PORT = process.env.PICO_PORT; // 수동 지정 (예: COM5, /dev/tty.usbmodem2122203)
const CIRCUITPY_VID = '239a';            // CircuitPython 장치 USB Vendor ID
const VALID_CMDS = new Set(['PLAY', 'REWIND', 'STOP', 'FWD', 'BACK']);

const app = express();
const server = http.createServer(app);
const io = new Server(server);

app.use(express.static(path.join(__dirname, 'public')));

// ---------------- Pico 시리얼 연결 ----------------
let pico = null;      // 연결된 SerialPort
let picoPath = null;
let scanning = false;

function broadcastStatus(socket = io) {
    socket.emit('pico-status', { connected: !!pico, path: picoPath });
}

// 포트 하나를 열어 PING → PICO-PLAYER 응답이 오는지 확인
function probe(portPath, timeoutMs = 1500) {
    return new Promise((resolve) => {
        const port = new SerialPort({ path: portPath, baudRate: 115200, autoOpen: false });
        const parser = port.pipe(new ReadlineParser({ delimiter: '\n' }));
        let done = false;

        const finish = (ok) => {
            if (done) return;
            done = true;
            clearTimeout(timer);
            parser.removeAllListeners('data');
            if (ok) return resolve({ port, parser });
            port.isOpen ? port.close(() => resolve(null)) : resolve(null);
        };

        const timer = setTimeout(() => finish(false), timeoutMs);
        parser.on('data', (line) => {
            if (line.trim() === 'PICO-PLAYER') finish(true);
        });
        port.on('error', () => finish(false));
        port.open((err) => {
            if (err) return finish(false);
            port.write('PING\n');
        });
    });
}

async function findCandidates() {
    if (PICO_PORT) return [PICO_PORT];
    const ports = await SerialPort.list();
    return ports
        .filter((p) => (p.vendorId || '').toLowerCase() === CIRCUITPY_VID)
        .map((p) => p.path);
}

function attach(port, parser) {
    pico = port;
    picoPath = port.path;
    console.log(`Pico 연결됨: ${picoPath}`);
    broadcastStatus();

    parser.on('data', (line) => {
        const cmd = line.trim();
        if (cmd === 'PICO-PLAYER') return;
        if (VALID_CMDS.has(cmd)) {
            console.log('Pico →', cmd);
            io.emit('cmd', cmd);
        }
    });

    const lost = () => {
        if (pico !== port) return;
        console.log('Pico 연결 끊김, 다시 찾는 중...');
        pico = null;
        picoPath = null;
        broadcastStatus();
    };
    port.on('close', lost);
    port.on('error', lost);
}

async function scan() {
    if (pico || scanning) return;
    scanning = true;
    try {
        for (const p of await findCandidates()) {
            const found = await probe(p);
            if (found) {
                attach(found.port, found.parser);
                break;
            }
        }
    } catch (e) {
        console.error('포트 검색 오류:', e.message);
    } finally {
        scanning = false;
    }
}

setInterval(scan, 2000);
scan();

// ---------------- 브라우저 연결 ----------------
io.on('connection', (socket) => {
    console.log('브라우저 연결됨');
    broadcastStatus(socket);
});

server.listen(PORT, () => {
    console.log(`Express 플레이어 서버 실행 중: http://localhost:${PORT}`);
    if (PICO_PORT) console.log(`Pico 포트 수동 지정: ${PICO_PORT}`);
});
