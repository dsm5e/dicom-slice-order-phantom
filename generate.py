"""Generate deterministic, fictitious geometric CT test data. No input files."""
import hashlib, io, uuid, zipfile, csv
from pathlib import Path
import numpy as np
from pydicom import dcmread
from pydicom.dataset import FileDataset, FileMetaDataset
from pydicom.uid import ExplicitVRLittleEndian, CTImageStorage

def uid(label):
    return '2.25.' + str(uuid.uuid5(uuid.NAMESPACE_URL,'https://ossidex.com/phantom/v1/'+str(label)).int)

def frame(k):
    y,x=np.mgrid[-64:64,-64:64]
    a=np.full((128,128),-1000,dtype='<i2')
    a[x*x+y*y<=54**2]=0
    a[(x+21)**2+y*y+(2*k-32)**2<=18**2]=800
    a[(x-22)**2+(y-4)**2<=10**2]=300
    a[(x-22)**2+(y+22)**2<=6**2]=k*25
    m=FileMetaDataset()
    m.TransferSyntaxUID=ExplicitVRLittleEndian
    m.MediaStorageSOPClassUID=CTImageStorage
    m.MediaStorageSOPInstanceUID=uid(k)
    m.ImplementationClassUID=uid('creator')
    d=FileDataset(None,{},file_meta=m,preamble=b'\0'*128)
    d.SOPClassUID=CTImageStorage
    d.SOPInstanceUID=uid(k)
    d.StudyInstanceUID=uid('study')
    d.SeriesInstanceUID=uid('series')
    d.FrameOfReferenceUID=uid('frame')
    d.Modality='CT'
    d.PatientName='SYNTHETIC^GEOMETRY'
    d.PatientID='PHANTOM-V1'
    d.PatientBirthDate=d.PatientSex=d.ReferringPhysicianName=d.AccessionNumber=d.PositionReferenceIndicator=d.KVP=d.AcquisitionNumber=''
    d.StudyID='1'
    d.StudyDate=d.ContentDate='20261227'
    d.StudyTime=d.ContentTime='120000'
    d.Manufacturer='Ossidex'
    d.SeriesDescription='Synthetic geometry - educational only'
    d.SeriesNumber=1
    d.InstanceNumber=k+1
    d.ImageType=['DERIVED','SECONDARY','AXIAL']
    d.PatientPosition='HFS'
    d.ImageOrientationPatient=[1,0,0,0,1,0]
    d.ImagePositionPatient=[-32,-32,k-16]
    d.PixelSpacing=[0.5,0.5]
    d.SliceThickness=1
    d.BitsAllocated=d.BitsStored=16
    d.HighBit=15
    d.PixelRepresentation=d.SamplesPerPixel=1
    d.PhotometricInterpretation='MONOCHROME2'
    d.Rows=d.Columns=128
    d.RescaleIntercept=0
    d.RescaleSlope=1
    d.RescaleType='HU'
    d.WindowCenter=200
    d.WindowWidth=1500
    d.PixelData=a.tobytes()
    f=io.BytesIO()
    d.save_as(f,enforce_file_format=True)
    f.seek(0)
    assert np.array_equal(dcmread(f).pixel_array,a)
    return f.getvalue()

with zipfile.ZipFile('geometry-v1.zip','w') as z:
    for k in range(33):
        b=frame(k)
        z.writestr(zipfile.ZipInfo('series/%03d.dcm'%(33-k)),b,compress_type=zipfile.ZIP_DEFLATED)
        if k==16: Path('center.dcm').write_bytes(b)
with zipfile.ZipFile('geometry-v1.zip') as z:
    assert z.testzip() is None
    data=[dcmread(io.BytesIO(z.read(n))) for n in z.namelist()]
    assert len({d.SOPInstanceUID for d in data})==33
    assert len({d.SeriesInstanceUID for d in data})==1
    assert [int(d.ImagePositionPatient[2]) for d in data]==list(range(-16,17))
    assert [int(d.pixel_array[42,86]) for d in data]==list(range(0,801,25))
    assert [int(d.pixel_array[64,43]) for d in data].count(800)==19
Path('SHA256SUMS').write_text(''.join(hashlib.sha256(Path(n).read_bytes()).hexdigest()+'  '+n+'\n' for n in ('center.dcm','geometry-v1.zip')))

with Path("expected.csv").open("w",newline="") as out:
    table=csv.writer(out,lineterminator="\n")
    table.writerow(["filename","instance_number","z_mm","marker_at_row42_col86","sphere_at_row64_col43"])
    for k in range(33):
        table.writerow([f"series/{33-k:03}.dcm",k+1,k-16,25*k,800 if abs(k-16)<=9 else 0])
