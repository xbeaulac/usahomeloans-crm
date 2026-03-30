import type {IAjaxResponse, ServiceResponse} from '@/common/httpService';
import {genericApiErrorHandler} from '@/common/httpService';
import type {IAttachment, S3SignedUrlData} from '@/types/general';
import {httpService} from '@/common/apiService';

class AttachmentService {
  s3UploadUrls(
    invoiceId: string,
    fileData: Array<{ index: number; name: string; type: string }>
  ): Promise<IAjaxResponse<S3SignedUrlData[]>> {
    return httpService
      .post<ServiceResponse<IAjaxResponse<S3SignedUrlData[]>>>(
        `/invoice/${invoiceId}/attch`,
        undefined,
        fileData
      )
      .then(genericApiErrorHandler);
  }

  s3DownloadUrl(
    invoiceId: string,
    rk: string
  ): Promise<IAjaxResponse<S3SignedUrlData>> {
    return httpService
      .get<ServiceResponse<IAjaxResponse<S3SignedUrlData>>>(
        `/invoice/${invoiceId}/attch/${encodeURIComponent(rk)}`,
        {'content-type': 'application/json'}
      )
      .then(genericApiErrorHandler);
  }

  attachmentsList(invoiceId: string): Promise<IAjaxResponse<IAttachment[]>> {
    return httpService
      .get<ServiceResponse<IAjaxResponse<IAttachment[]>>>(
        `/invoice/${invoiceId}/attch`,
        {'content-type': 'application/json'}
      )
      .then(genericApiErrorHandler);
  }

  deleteAttachment(
    invoiceId: string,
    rk: string
  ): Promise<IAjaxResponse<void>> {
    return httpService
      .delete<ServiceResponse<IAjaxResponse<void>>>(
        `/invoice/${invoiceId}/attch/${encodeURIComponent(rk)}`,
        {'content-type': 'application/json'}
      )
      .then(genericApiErrorHandler);
  }
}

export default new AttachmentService();
