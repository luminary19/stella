# Generates STELLA production photographic/render assets via the BARE codex-imagegen helper.
# Each asset writes into its own subfolder under public/images/_raw so processing is deterministic.
$ErrorActionPreference = "Continue"
$helper = "C:\Users\hoang\Lumicity\Infrastructure\.claude\skills\codex-imagegen\scripts\codex-image.ps1"
$root   = "C:\Users\hoang\Lumicity\Projects\Personal\Frotend-tests\stella"
$raw    = Join-Path $root "public\images\_raw"
$ref    = Join-Path $root ".atelier\moodboards\chosen-reference.png"
New-Item -ItemType Directory -Force -Path $raw | Out-Null

function Gen($name, $size, $prompt, $anchor, $count) {
  $out = Join-Path $raw $name
  New-Item -ItemType Directory -Force -Path $out | Out-Null
  "==== GEN $name ($size) $(Get-Date -Format HH:mm:ss) ===="
  if ($anchor) {
    & $helper -Prompt $prompt -OutDir $out -Size $size -Anchor $ref -Count $count
  } else {
    & $helper -Prompt $prompt -OutDir $out -Size $size -Count $count
  }
  "==== END $name exit=$LASTEXITCODE ===="
}

Gen "supercar" "1536x1024" "Photoreal red mid-engine Italian supercar, three quarter front view, parked on an empty race track, bright cool overcast daylight, cool color grade, crisp clean reflections, motorsport, ultra detailed, sharp, no text, no logos, no watermark, no people, bright exposure suited to a light background" $false 1

Gen "process-parts" "1024x1536" "Top down arrangement of precision machined automotive parts on a pale neutral surface, billet aluminium engine block, cross drilled steel brake rotor, hardened steel gears, forged pistons, connecting rods, brushed metal and graphite finishes, bright cool studio lighting, technical and clean, no red parts, no text, no logos, paper white background" $false 1

Gen "hero-rotor" "1024x1024" "A single cross drilled automotive brake rotor at a three quarter angle, centered, split exactly down the vertical middle: the LEFT half drawn as blueprint blue exploded technical wireframe line art with concentric construction circles and thin radial spokes on paper, the RIGHT half a photoreal brushed steel cross drilled metal disc with a black mounting hat, soft cool studio light, warm paper white background, engineering drawing aesthetic, no text, no numbers, no dimension labels, no callouts" $true 2

"==== ALL DONE $(Get-Date -Format HH:mm:ss) ===="
