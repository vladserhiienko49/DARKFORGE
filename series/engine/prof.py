import cProfile, pstats, numpy as np
import scenes, knight, npcs
K=knight.make_rig(); hall=scenes.crypt_scene('hall')
pose=knight.walk_pose(1.0); a=[dict(rig=K,pose=pose,root=(0,knight.ground_offset(K,pose)),x=11.0,hide=('sword_hand',))]
cam=dict(x=12.0,y=1.35,ps=260)
scenes.compose(hall,cam,1.0,a)
cProfile.run('scenes.compose(hall,cam,1.1,a)','/tmp/p.out')
pstats.Stats('/tmp/p.out').sort_stats('cumtime').print_stats(14)
