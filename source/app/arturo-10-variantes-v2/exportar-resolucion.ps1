param([Parameter(Mandatory=$true)][string]$ManifestPath)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$arturoManifest = Get-Content -LiteralPath $ManifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
$arturoReport = @()
foreach ($arturoItem in $arturoManifest) {
    $arturoSource = [System.Drawing.Image]::FromFile($arturoItem.original)
    try {
        $arturoHeight = 3840
        $arturoWidth = [int][Math]::Round($arturoSource.Width * $arturoHeight / $arturoSource.Height)
        $arturoExport = New-Object System.Drawing.Bitmap($arturoWidth, $arturoHeight, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb)
        try {
            $arturoExport.SetResolution(300, 300)
            $arturoGraphics = [System.Drawing.Graphics]::FromImage($arturoExport)
            $arturoAttributes = New-Object System.Drawing.Imaging.ImageAttributes
            try {
                $arturoGraphics.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceCopy
                $arturoGraphics.CompositingQuality = [System.Drawing.Drawing2D.CompositingQuality]::HighQuality
                $arturoGraphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
                $arturoGraphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
                $arturoGraphics.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
                $arturoAttributes.SetWrapMode([System.Drawing.Drawing2D.WrapMode]::TileFlipXY)
                $arturoRect = New-Object System.Drawing.Rectangle(0, 0, $arturoWidth, $arturoHeight)
                $arturoGraphics.DrawImage($arturoSource, $arturoRect, 0, 0, $arturoSource.Width, $arturoSource.Height, [System.Drawing.GraphicsUnit]::Pixel, $arturoAttributes)
                $arturoExport.Save($arturoItem.export, [System.Drawing.Imaging.ImageFormat]::Png)
            } finally {
                $arturoGraphics.Dispose()
                $arturoAttributes.Dispose()
            }
            $arturoReport += [PSCustomObject]@{
                slug = $arturoItem.slug
                style = $arturoItem.style
                original = $arturoItem.original
                originalWidth = $arturoSource.Width
                originalHeight = $arturoSource.Height
                export = $arturoItem.export
                exportWidth = $arturoWidth
                exportHeight = $arturoHeight
                resampled = $true
                method = 'HighQualityBicubic; preserved aspect ratio; no new generated detail'
            }
        } finally { $arturoExport.Dispose() }
    } finally { $arturoSource.Dispose() }
}
$arturoReport | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path (Split-Path -Parent $ManifestPath) 'dimensiones-verificadas.json') -Encoding UTF8
$arturoReport | Select-Object slug,originalWidth,originalHeight,exportWidth,exportHeight | Format-Table -AutoSize

