// Import owner-approved photos without embedding EXIF, GPS or other metadata.
// Requires sharp; PHOTO_SHARP_MODULE can point to an existing installation.
const sharp = require(process.env.PHOTO_SHARP_MODULE || 'sharp');
const { mkdirSync } = require('node:fs');
const { resolve, join } = require('node:path');
const source = process.argv[2];
if (!source) throw new Error('Usage: node scripts/import_photos.cjs SOURCE_DIRECTORY');
const destination = resolve(__dirname, '../site/assets/photos/2025');
mkdirSync(destination, { recursive: true });
(async () => {
  for (let number = 1; number <= 10; number++) {
    const output = join(destination, `freshman-${String(number).padStart(2, '0')}.webp`);
    // Orient before discarding metadata; retain original pixels and compositions.
    await sharp(join(source, `${number}-Photo-${number}.jpg`)).rotate().webp({ lossless: true }).toFile(output);
    const metadata = await sharp(output).metadata();
    if (metadata.exif || metadata.iptc || metadata.xmp || metadata.icc) throw new Error('Unexpected metadata in ' + output);
    console.log(`Photo ${number}: ${metadata.width}×${metadata.height}; metadata removed.`);
  }
})().catch(error => { console.error(error.message); process.exitCode = 1; });
