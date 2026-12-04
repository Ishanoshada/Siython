# Examples

This folder contains a PNG file and a Python script, plus their Sinhala-script
encrypted `.sinh` examples.

The checked-in encrypted samples use the public demo passphrase
`siython-demo-only`. It is for demonstration only; use a strong, private
passphrase for your own files.

```console
siython decode-file "file-example.sinh" "restored.png" -p siython-demo-only
siython python-run "python-example.sinh" -p siython-demo-only
```

To create your own encrypted copies, run:

```console
siython encode-file "file-example.png" "file-example.sinh" -p mypass
siython python-encode "python-example.py" "python-example.sinh" -p mypass
```
