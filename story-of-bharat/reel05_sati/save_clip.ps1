param([string]$Out)
Add-Type -AssemblyName System.Windows.Forms; Add-Type -AssemblyName System.Drawing
$img = [System.Windows.Forms.Clipboard]::GetImage()
if ($img) { $img.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png); "saved $($img.Width)x$($img.Height) -> $Out" } else { "NO IMAGE" }
