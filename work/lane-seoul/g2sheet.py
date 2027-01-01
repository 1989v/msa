import sys; from PIL import Image
A='~/.cache/msa-diorama/lane-seoul/after/'; N=sys.argv[1:]; z=Image.new('RGB',(1810,885+585*((len(N)+1)//2))); z.paste(Image.open(A+'gold.jpg'),(0,0))
for k,n in enumerate(N): z.paste(Image.open(A+f'g2/{n}.jpg').resize((900,579),3),(k%2*910,885+k//2*585))
z.save(A+'g2/sheet.jpg',quality=92)
