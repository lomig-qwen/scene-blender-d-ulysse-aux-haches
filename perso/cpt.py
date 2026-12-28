import bpy
from collections import Counter
c=Counter((o.name.split('.')[0].rstrip('0123456789'),o.type,o.hide_render) for o in bpy.data.objects); print('CPT',[ (k,v) for k,v in c.items() if not k[0].startswith('E_')])
