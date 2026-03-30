import {
  genericApiErrorHandler,
  HTTPService,
  type IAjaxResponse,
  type ServiceResponse
} from '@/common/httpService';
import { isLocal } from '@/common/utils';
import type { ILead, ITask } from '@/types/lead-types';

const apiStage = import.meta.env.VITE_PAR0_API_STAGE;
const apiVersion = import.meta.env.VITE_PAR0_API_VERSION;


const apiBase: string = import.meta.env.VITE_PAR0_API_BASE;

console.log({apiBase, apiStage, apiVersion})

const parHttpService = HTTPService.getService({
  baseURL: apiBase,
  sendTokenByDefault: false,
  blacklist: ['/authorize', '/login', '/.well-known/', '/oauth/', '/change_password'],
  whitelist: '/'
});

export interface IChangePwArgs {
  session_id: string,
  username: string,
  password: string,
  password_new: string
}

export interface IMfaStatus {
  mfa_status: string
}

export interface IMfaSecret {
  mfa_secret: string
}

class Par0Service {
  private app_name: string = '';

  getAppName(): string {
    return this.app_name;
  }

  setAppName(appName: string) {
    this.app_name = appName.toLowerCase().replace(/[^a-z0-9]/, '').substring(0, 6);
    if (isLocal) {
      parHttpService.instance.defaults.baseURL = import.meta.env.VITE_PAR0_API_BASE || '';
    } else {
      parHttpService.instance.defaults.baseURL = import.meta.env.VITE_PAR0_SITE_BASE || '';
    }
  }

  changePassword(args: IChangePwArgs) {

    const response = parHttpService
      .post<ServiceResponse<IAjaxResponse<any>>>(`/change_password`, undefined, args as any)
      .then(genericApiErrorHandler);

    return response;
  }

  mfaInit(password: string) {
    const response = parHttpService
      .post<ServiceResponse<IAjaxResponse<any>>>(`/init_mfa`, undefined, {
        mode: 'register',
        password
      })
      .then(genericApiErrorHandler);

    return response;
  }

  mfaRemove(password: string) {
    const response = parHttpService
      .post<ServiceResponse<IAjaxResponse<any>>>(`/init_mfa`, undefined, {
        mode: 'remove',
        password
      })
      .then(genericApiErrorHandler);

    return response;
  }

  mfaStatus() {
    const response = parHttpService
      .post<ServiceResponse<IAjaxResponse<IMfaStatus>>>(`/init_mfa`, undefined, {
        mode: 'status'
      })
      .then(genericApiErrorHandler);

    return response;
  }

  mfaSecret() {
    const response = parHttpService
      .post<ServiceResponse<IAjaxResponse<IMfaSecret>>>(`/init_mfa`, undefined, {
        mode: 'secret'
      })
      .then(genericApiErrorHandler);

    return response;
  }


  mfaVerify(mfa_code: string) {
    const response = parHttpService
      .post<ServiceResponse<IAjaxResponse<any>>>(`/init_mfa`, undefined, {
        mode: 'validate',
        mfa_code
      })
      .then(genericApiErrorHandler);

    return response;
  }

  mfaQrCode() {
    const response = parHttpService
      .post<Blob>(`/init_mfa`, {
          'Accept': 'image/png,*/*'
        }, {
          mode: 'qr'
        },
        {responseType: 'blob'}
      );
    // .then(genericApiErrorHandler);
    return response;
  }
}

export default new Par0Service();
