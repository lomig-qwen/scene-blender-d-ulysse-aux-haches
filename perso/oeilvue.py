import re
s=open('/home/user/scene-blender-d-ulysse-aux-haches/perso/neutre.py').read()
s=s.replace("Z={","Z={'oeil':((.085,-.01,1.725),.10),'barbe':((.075,-.01,1.665),.17),'manche':((1.55,-.1,1.30),.14),",1)
exec(s)
