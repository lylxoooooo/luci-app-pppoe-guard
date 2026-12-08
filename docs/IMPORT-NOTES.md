# RC3-1 public source import

Runtime, LuCI, packaging and builder files are byte-identical to the RC3-1 source archive. Original documentation is in `docs/`. The factory image fingerprint was omitted from the public design document; runtime compatibility checks are retained. The UI test uses an optional local theme file and a sample log filename. No original firmware, real logs or private network configuration is included.

After browser upload, restore executable Git modes (100755) for these paths before building:

- `root/etc/init.d/pppoe-guard`
- `root/usr/sbin/pppoe-guard`
- `root/usr/libexec/rpcd/pppoe.guard`
- `packaging/postinst`
- `packaging/prerm`
- `packaging/postrm`

Other files are 100644. `RC3-SOURCE-SHA256SUMS.txt` records file contents before import; it excludes itself and these notes. Historical test results are not new GitHub CI results.
