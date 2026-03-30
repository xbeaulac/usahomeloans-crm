import {
  genericApiErrorHandler,
  HTTPService,
  type IAjaxResponse,
  type ServiceResponse
} from '@/common/httpService';
import type {ILead} from '@/types/lead-types';

const apiStage = import.meta.env.VITE_LEAD_API_STAGE;
const apiVersion = import.meta.env.VITE_LEAD_API_VERSION;

// TODO: Get this from the APIGW stage
const apiBase: string = `/${apiStage}`;
const leadHttpService = HTTPService.getService({
  baseURL: apiBase,
  sendTokenByDefault: false,
  blacklist: ['/v1/pub'],
  whitelist: '/',
});

class LeadService {
  health() {
    return leadHttpService
      .get<ServiceResponse<IAjaxResponse<any>>>(`/${apiVersion}/health`)
      .then(genericApiErrorHandler);
  }

  getLeadList() {
    const response = leadHttpService
      .post<ServiceResponse<IAjaxResponse<ILead[]>>>(`/${apiVersion}/lead/search`)
      .then(genericApiErrorHandler);

    return response;
  }

  contactMe(lead: ILead) {
    const response = leadHttpService
      .post<ServiceResponse<IAjaxResponse<ILead[]>>>(`/${apiVersion}/pub/lead`, undefined, JSON.stringify(lead))
      .then(genericApiErrorHandler);

    return response;
  }

  contactMeEmail(email: string) {
    const response = leadHttpService
      .post<ServiceResponse<IAjaxResponse<ILead[]>>>(`/${apiVersion}/pub/email`, undefined, JSON.stringify({'email': email}))
      .then(genericApiErrorHandler);

    return response;
  }

  getLeadDetails(leadId: string) {
    const response = leadHttpService
      .get<ServiceResponse<IAjaxResponse<ILead>>>(`/${apiVersion}/lead/${leadId}`)
      .then(genericApiErrorHandler);

    return response;
  }
}

export default new LeadService();
