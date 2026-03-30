import {
  genericApiErrorHandler,
  HTTPService,
  type IAjaxResponse,
  type ServiceResponse
} from '@/common/httpService';
import type {ILead, ILogEntry, ITask} from '@/types/lead-types';

const apiStage = import.meta.env.VITE_LEAD_API_STAGE;
const apiVersion = import.meta.env.VITE_LEAD_API_VERSION;

// TODO: Get this from the APIGW stage
const apiBase: string = `/${apiStage}`;
const leadHttpService = HTTPService.getService({
  baseURL: apiBase,
  sendTokenByDefault: false,
  blacklist: ['/v1/pub'],
  whitelist: '/'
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

  addLogEntry(lead: ILead, body: string, userid: string, userName: string) {
    const logEntry = {'userId': userid, 'userName': userName, 'body': body};
    const response = leadHttpService
      .post<ServiceResponse<IAjaxResponse<ITask>>>(`/${apiVersion}/lead/${lead.id}/log`, undefined, JSON.stringify(logEntry))
      .then(genericApiErrorHandler);

    return response;
  }

  saveTask(task: ITask) {
    const response = leadHttpService
      .put<ServiceResponse<IAjaxResponse<ITask>>>(`/${apiVersion}/task/${task.id}`, undefined, JSON.stringify(task))
      .then(genericApiErrorHandler);

    return response;
  }

  saveLogEntry(logEntry: ILogEntry) {
    const response = leadHttpService
      .put<ServiceResponse<IAjaxResponse<ILogEntry>>>(`/${apiVersion}/log/${logEntry.id}`, undefined, JSON.stringify(logEntry))
      .then(genericApiErrorHandler);

    return response;
  }

  deleteLogEntry(logEntry: ILogEntry) {
    const response = leadHttpService
      .delete<ServiceResponse<IAjaxResponse<ILogEntry>>>(`/${apiVersion}/log/${logEntry.id}`, undefined, JSON.stringify(logEntry))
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
