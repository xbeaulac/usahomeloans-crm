// States
// ...
// - paid will come externally from SAP somehow. We need an APIGW endpoint to allow SAP to set status to paid on an lead
// ...
//

export interface S3SignedUrlData {
  index: number;
  url: string;
}


export class UploadableFile {
  public file: File;
  public id: string;
  public url: string;
  public status: null;
  public percentage: number;
  public message: string;

  constructor(file: File) {
    this.file = file;
    this.id = `${file.name}-${file.size}-${file.lastModified}-${file.type}`;
    this.url = URL.createObjectURL(file);
    this.status = null;
    this.percentage = 0;
    this.message = '';
  }
}
