"""Build a local, unsigned VSIX without downloading a packaging tool."""
from html import escape
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'integrations' / 'vscode'


def build(output):
    package = json.loads((SOURCE / 'package.json').read_text(encoding='utf-8'))
    meta = {k: escape(package[k]) for k in ('name', 'displayName', 'version', 'publisher', 'description')}
    engine = escape(package['engines']['vscode'])
    manifest = f'''<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
  <Metadata>
    <Identity Language="en-US" Id="{meta['name']}" Version="{meta['version']}" Publisher="{meta['publisher']}"/>
    <DisplayName>{meta['displayName']}</DisplayName>
    <Description xml:space="preserve">{meta['description']}</Description>
    <Categories>Other</Categories>
    <Properties>
      <Property Id="Microsoft.VisualStudio.Code.Engine" Value="{engine}"/>
      <Property Id="Microsoft.VisualStudio.Code.ExtensionKind" Value="workspace"/>
    </Properties>
  </Metadata>
  <Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation>
  <Dependencies/>
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Content.Details" Path="extension/README.md" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Content.License" Path="extension/LICENSE.txt" Addressable="true"/>
  </Assets>
</PackageManifest>'''
    types = {'json': 'application/json', 'js': 'application/javascript', 'txt': 'text/plain',
             'md': 'text/markdown', 'vsixmanifest': 'text/xml'}
    with ZipFile(output, 'x', ZIP_DEFLATED) as archive:
        archive.writestr('extension.vsixmanifest', manifest)
        archive.writestr('[Content_Types].xml',
                         '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">' +
                         ''.join(f'<Default Extension="{key}" ContentType="{val}"/>' for key, val in types.items()) +
                         '</Types>')
        for name in ('package.json', 'README.md', 'extension.js'):
            archive.writestr('extension/' + name, (SOURCE / name).read_bytes())
        archive.writestr('extension/LICENSE.txt', (ROOT / 'LICENSE').read_bytes())


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Provide a new output .vsix path')
    build(sys.argv[1])
