"""Legacy launcher shim. Prefer: 'python -m cfc.gui' or the 'cfc-gui' entry point."""
from cfc.gui import main

if __name__ == '__main__':
    main()
    