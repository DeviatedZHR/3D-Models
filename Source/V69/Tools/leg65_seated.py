"""Shared P1 seat transfer. Head and torso from CMU. Wrist rotation shifts in response to depth, not the motion's time."""
source=(v58/'sitting.py').read_text('utf8')
source=source.replace("foot=delta(side+'足首')","""shoe=Matrix(d['foot'+code][i]).to_quaternion()
   u=Q(Vector(d['thigh'+code][i]),-.44*shoe.to_euler().z)@u
   l=Q(Vector(d['shin'+code][i]),-.70*shoe.to_euler().z)@l
   foot=shoe@delta(side+'足首')""").replace("foot.inverted()@delta(side+'つま先')","foot.inverted()@shoe@delta(side+'つま先')")
source=source.replace("fold=float(d['seat_weight'][i])","fold=smooth((weight-.63)/.36)")
source=source.replace("arm=Q(Y,-sg*(.067+.024*smooth(bend/.45)-.052*fold+.078*fold*smooth((-bend-.012)/.07)))","arm=Q(Y,-sg*(.032+.023*active+.023*smooth(bend/.45)+.041*fold))")
source=source.replace("   # Turn the palms","""   def net(n):
    b=A[side+n].bone.matrix_local.to_quaternion()
    return b@dt[side+n]@b.inverted()
   align=chest@net('肩')
   # Keep the elbow and cuff forward as the body reclines.
   balance=smooth((weight-.61)/.24)*(1.-smooth((weight-.88)/.12))
   lean=fold*(.246-.575*bend)+.118*balance
   dt[side+'腕']=local(side+'腕',align.inverted()@Q(x,-lean)@align@net('腕'))
   align=align@net('腕')
   elbow=side+'ひじ';wrist=side+'手首'
   fold_track=fold*(1.-.26*smooth((bend-.24)/.30))
   # Support the hands about the lap with one palm a little above the other.
   settled=smooth((weight-.88)/.115)*(1.-smooth((bend-.18)/.17))
   hinge=.142-.19*bend-.026*settled-.76*(d['flex'+code][i]-.79)-.48*(d['swing'+code][i]-.135)
   sweep=Q(z,-sg*(.257*fold_track-.046*settled))@Q(x,-(hinge+.012*sg)*fold+lean-.24*balance)
   dt[elbow]=local(elbow,align.inverted()@sweep@align@net('ひじ'))
   align=align@net('ひじ')@net('手捩')
   palm=Q(z,-sg*(.685*fold_track+.19*settled))@Q(x,-.047*fold_track+(.19-.029*sg)*settled)
   dt[wrist]=local(wrist,align.inverted()@palm@align@net('手首'))
   # Turn the palms""")
exec(source)
