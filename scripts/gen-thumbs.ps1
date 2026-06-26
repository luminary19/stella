# Generates per-part blueprint line-art thumbnails for the parts-grid cards.
$ErrorActionPreference = "Continue"
$helper = "C:\Users\hoang\Lumicity\Infrastructure\.claude\skills\codex-imagegen\scripts\codex-image.ps1"
$root   = "C:\Users\hoang\Lumicity\Projects\Personal\Frotend-tests\stella"
$raw    = Join-Path $root "public\images\_raw\thumbs"
New-Item -ItemType Directory -Force -Path $raw | Out-Null

$style = "thin blueprint blue technical line drawing on warm paper white background, engineering schematic line art, single color blue lines only, front elevation, clean, no text, no numbers, no dimension labels, no shading, no fill, no photoreal"

$parts = @(
  @{ slug = "v12-engine";    subject = "a V12 automotive engine block with cylinder banks and intake" },
  @{ slug = "brake-caliper"; subject = "a 6-piston brake caliper mounted over a cross drilled brake rotor" },
  @{ slug = "turbocharger";  subject = "a twin-scroll turbocharger with snail housing and compressor" },
  @{ slug = "gearbox";       subject = "an automotive dual-clutch gearbox transmission with gears and shafts" },
  @{ slug = "coilover";      subject = "a coilover suspension damper with coil spring and top mount" }
)

foreach ($p in $parts) {
  $out = Join-Path $raw $p.slug
  New-Item -ItemType Directory -Force -Path $out | Out-Null
  "==== THUMB $($p.slug) $(Get-Date -Format HH:mm:ss) ===="
  & $helper -Prompt "$($p.subject), $style" -OutDir $out -Size 1024x1024 -Count 1
  "==== END $($p.slug) exit=$LASTEXITCODE ===="
}
"==== THUMBS DONE $(Get-Date -Format HH:mm:ss) ===="
