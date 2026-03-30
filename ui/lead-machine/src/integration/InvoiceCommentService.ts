import { genericApiErrorHandler } from "@/common/httpService";
import type { IAjaxResponse, ServiceResponse } from "@/common/httpService";
import type { IInvoiceComment } from "@/types/general";
import { httpService } from "@/common/apiService";

export type AddCommentBackendData = { author_name?: string; text: string };
export type EditCommentBackendData = AddCommentBackendData & { rk: string };

class InvoiceCommentService {
  readComments(invoiceId: string): Promise<IAjaxResponse<IInvoiceComment[]>> {
    return httpService
      .get<ServiceResponse<IAjaxResponse<IInvoiceComment[]>>>(
        `/invoice/${invoiceId}/comment`,
        { "content-type": "application/json" }
      )
      .then(genericApiErrorHandler);
  }

  addComment(
    invoiceId: string,
    comment: { author_name?: string; text: string }
  ): Promise<IAjaxResponse<IInvoiceComment>> {
    return httpService
      .post<ServiceResponse<IAjaxResponse<IInvoiceComment>>>(
        `/invoice/${invoiceId}/comment`,
        { "content-type": "application/json" },
        JSON.stringify(comment)
      )
      .then(genericApiErrorHandler);
  }

  modifyComment(
    invoiceId: string,
    comment: EditCommentBackendData
  ): Promise<IAjaxResponse<IInvoiceComment>> {
    return httpService
      .put<ServiceResponse<IAjaxResponse<IInvoiceComment>>>(
        `/invoice/${invoiceId}/comment/${encodeURIComponent(comment.rk)}`,
        { "content-type": "application/json" },
        JSON.stringify(comment)
      )
      .then(genericApiErrorHandler);
  }

  deleteComment(invoiceId: string, rk: string): Promise<IAjaxResponse<void>> {
    return httpService
      .delete<ServiceResponse<IAjaxResponse<void>>>(
        `/invoice/${invoiceId}/comment/${encodeURIComponent(rk)}`,
        { "content-type": "application/json" }
      )
      .then(genericApiErrorHandler);
  }
}

export default new InvoiceCommentService();
