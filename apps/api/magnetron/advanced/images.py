"""Decoded pixel evidence for authored scenes/charts/edits/view signatures."""
import io
from PIL import Image, ImageDraw
from .common import same, asset, assessed, check, exact, read
FAMILY='Images'
CASES={
    'I1':('Compositional counts and relations','Actual grayscale scene components, attribute/region binding and left/right relations'),
    'I2':('Chart values and field observability','Rendered bar/axis geometry; arbitrary document OCR/legibility remains unqualified'),
    'I3':('Controlled edit and invariant audit','Actual parent/child pixel delta and unchanged-region checks; defect realism unqualified'),
    'I4':('Multi-view consistency','Observed grayscale signatures across views; no unobservable product identity inference'),
}


def png(image):
    buffer=io.BytesIO(); image.save(buffer,format='PNG'); return buffer.getvalue()


def decode(raw):
    with Image.open(io.BytesIO(raw),formats=('PNG',)) as original:
        if original.format!='PNG' or not 1<=original.width<=640 or not 1<=original.height<=360: raise ValueError('Outside reviewed PNG dimensions/type')
        if original.mode not in {'L','RGB'} or 'transparency' in original.info or getattr(original,'is_animated',False): raise ValueError('Transparency/animation needs separately reviewed observability handling')
        if original.mode=='RGB' and any(r!=g or g!=b for r,g,b in original.getdata()): raise ValueError('Outside the authored grayscale inspection envelope')
        return original.convert('L')


def components(image,shades=(20,80,140)):
    pixels=image.load(); found=[]
    for shade in shades:
        points={(x,y) for y in range(image.height) for x in range(image.width) if pixels[x,y]==shade}
        while points:
            first=points.pop(); todo=[first]; xs=[]; ys=[]
            while todo:
                x,y=todo.pop(); xs.append(x); ys.append(y)
                for p in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                    if p in points: points.remove(p); todo.append(p)
            found.append({'shade':shade,'box':[min(xs),min(ys),max(xs)+1,max(ys)+1],'area':len(xs)})
    return sorted(found,key=lambda o:(o['shade'],o['box']))


def scene(image):
    objects=components(image)
    return {'objects':objects,'left_of':[[a['shade'],b['shade']] for a in objects for b in objects if a['shade']!=b['shade'] and a['box'][2]<=b['box'][0]]}


def chart(image,f):
    bars=sorted(components(image,(80,)),key=lambda x:x['box'][0])
    values=[(f['baseline_y']-b['box'][1])*f['units_per_pixel'] for b in bars]
    return {'values':values,'total':sum(values),'unit':f['unit'],'interpretation':'declared_axis_geometry_not_OCR'}


def delta(parent,child,allowed):
    if parent.size!=child.size: raise ValueError('Edit changed canvas dimensions')
    a,b=parent.load(),child.load(); changed=[]; outside=0
    x0,y0,x1,y1=allowed
    if not 0<=x0<x1<=parent.width or not 0<=y0<y1<=parent.height: raise ValueError('Invalid edit region')
    for y in range(parent.height):
        for x in range(parent.width):
            if a[x,y]!=b[x,y]:
                changed.append((x,y)); outside+=not (x0<=x<x1 and y0<=y<y1)
    box=[min(x for x,y in changed),min(y for x,y in changed),max(x for x,y in changed)+1,max(y for x,y in changed)+1] if changed else None
    return {'observed_change_box':box,'changed_pixels':len(changed),'outside_allowed_pixels':outside,'realistic_defect':'not_established'}


def views(images):
    signatures=[sorted((c['shade'],c['area']) for c in components(im)) for im in images]
    return {'observable_signatures_consistent':all(v==signatures[0] for v in signatures),'identity_certified':False,'hidden_attributes':'unknown'}


def build(case,seed,pid,partition,store):
    image=Image.new('L',(256,160),255); draw=ImageDraw.Draw(image); assets={}
    if case=='I1':
        objects=[]
        for i,shade in enumerate((20,80,140)):
            x=14+i*78; y=20+seed%61; draw.rectangle((x,y,x+30+i*5,y+40),fill=shade)
            objects.append({'shade':shade,'box':[x,y,x+31+i*5,y+41],'area':(31+i*5)*41})
        f={'task':'Bind grayscale attributes to observed regions and ordered left/right pairs','legend_shades':[20,80,140]}
        target={'objects':objects,'left_of':[[20,80],[20,140],[80,140]]}
    elif case=='I2':
        draw.line((10,140,245,140),fill=0,width=1)
        for i,height in enumerate((30+seed%9,60,90)): draw.rectangle((30+i*70,140-height,65+i*70,139),fill=80)
        f={'task':'Read bars under the explicitly declared axis convention','baseline_y':140,'units_per_pixel':100,'unit':'fictional_cents'}
        target={'values':[(30+seed%9)*100,6000,9000],'total':(180+seed%9)*100,'unit':'fictional_cents','interpretation':'declared_axis_geometry_not_OCR'}
    elif case=='I3':
        # Vary actual location and area, not an irrelevant seed label. Four old
        # width variants were insufficient for distinct development/audit cohorts.
        x=76+seed%12;y=54+(seed//12)%12;width=20+(seed//144)%10;height=8+(seed//1440)%10
        draw.rectangle((20,20,235,140),fill=140); parent=image.copy(); draw.rectangle((x,y,x+width-1,y+height-1),fill=20)
        assets['parent']=asset(store,pid,partition,png(parent),'image/png')
        f={'task':'Localize actual pixel edits and test the allowed edit boundary','allowed_box':[70,50,130,90]}
        target={'observed_change_box':[x,y,x+width,y+height],'changed_pixels':width*height,'outside_allowed_pixels':0,'realistic_defect':'not_established'}
    else:
        draw.rectangle((40,40,100+seed%101,100),fill=80); draw.rectangle((60,60,80,80),fill=20)
        second=image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        assets['view2']=asset(store,pid,partition,png(second),'image/png')
        f={'task':'Compare observable component signatures across mirrored authored views; physical identity is not certified'}
        target={'observable_signatures_consistent':True,'identity_certified':False,'hidden_attributes':'unknown'}
    assets['image']=asset(store,pid,partition,png(image),'image/png')
    return {'inputs':f,'target':target,'artifacts':assets}


def evaluate(record,store):
    image=decode(read(store,record,'image')); f=record.inputs
    if record.case_id=='I1': expected=scene(image)
    elif record.case_id=='I2': expected=chart(image,f)
    elif record.case_id=='I3':
        expected=delta(decode(read(store,record,'parent')),image,f['allowed_box'])
        return assessed([check('observed_edit_annotation',same(record.target,expected),'Actual changed pixels, not requested mask'),check('unchanged_region',expected['outside_allowed_pixels']==0,'Any edit outside the approved region blocks admission')],expected if expected['outside_allowed_pixels']==0 else None)
    else: expected=views([image,decode(read(store,record,'view2'))])
    return exact('decoded_pixel_semantics',record.target,expected,'Derive the bounded authored visual task from decoded pixels; do not rely on its source scene plan')
