param(
  [Parameter(Mandatory=$true)][string]$Version
)

Write-Output "Creating git tag $Version"
git tag -a $Version -m "Release $Version"
git push origin $Version

if (Get-Command gh -ErrorAction SilentlyContinue) {
  Write-Output "Creating GitHub release via gh CLI"
  gh release create $Version --title $Version --notes "Release $Version"
} else {
  Write-Output "gh CLI not found; created git tag only. Install GitHub CLI and run this script again to create a GH release."
}
