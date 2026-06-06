param(
  [Parameter(Mandatory=$true)]
  [string]
  $Tag
)

git tag $Tag
git push origin $Tag

Write-Host "Tag pushed: $Tag"
Write-Host "GitHub Actions will build and create a release automatically."
