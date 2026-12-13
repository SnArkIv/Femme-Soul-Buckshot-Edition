import fs from 'node:fs'
import path from 'node:path'
import { pathToFileURL } from 'node:url'

const [base, output, library] = process.argv.slice(2)
const { decompress } = await import(pathToFileURL(library))
const toc = fs.readFileSync(base + '.utoc')
const container = fs.readFileSync(base + '.ucas')
const count = toc.readUInt32LE(24)
const blockSize = toc.readUInt32LE(44)
const directory = toc.readUInt32LE(20) + 22 * count + 4 * toc.readUInt32LE(84)
const entries = []
const bulk = new Map()

// Only the verified Windows build is supported. The chunk ID links a sound
// header to its bulk payload, whose blocks may use different compression.
for (let index = 0; index < count; index++) {
    const id = 144 + index * 12
    const type = toc[id + 11]
    if (type !== 1 && type !== 2) continue
    const key = toc.subarray(id, id + 8).toString('hex')
    const position = 144 + count * 12 + index * 10
    const start = toc.readUIntBE(position, 5)
    const size = toc.readUIntBE(position + 5, 5)
    const blocks = []
    for (let i = Math.floor(start / blockSize); i < Math.ceil((start + size) / blockSize); i++) {
        const record = directory + 12 * i
        const offset = toc.readUIntLE(record, 5)
        const length = toc.readUIntLE(record + 5, 3)
        blocks.push({
            bytes: container.subarray(offset, offset + length),
            raw: toc.readUIntLE(record + 8, 3),
            compressed: toc[record + 11]
        })
    }
    const entry = {key, blocks, size, part: toc.readUInt16BE(id + 8)}
    if (type === 1) entries.push(entry)
    else {
        if (!bulk.has(key)) bulk.set(key, [])
        bulk.get(key).push(entry)
    }
}

function read(entry) {
    const chunks = entry.blocks.map(b => b.compressed ? decompress(b.bytes, b.raw) : b.bytes)
    return Buffer.concat(chunks).subarray(0, entry.size)
}

for (const entry of entries) {
    if (!entry.blocks.some(b => b.bytes.includes('ABEU'))) continue
    const data = read(entry)
    const match = data.toString('latin1').match(/BINKA([\w-]+)\/Game\/Bacchus\/Audio\/(Voice|BGM)/)
    if (!match) continue
    const name = match[1]
    if (!/^(BAR_|BATTLE_|bgm\d{3}$|bgm\d{3}-1$)/.test(name)) continue
    const parts = bulk.get(entry.key).sort((a,b) => a.part - b.part)
    const sound = Buffer.concat([data.subarray(data.indexOf('ABEU')), ...parts.map(read)])
    fs.writeFileSync(path.join(output, name + '.bin'), sound)
}
