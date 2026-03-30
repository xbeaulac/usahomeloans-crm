import {
  genericApiErrorHandler,
  HTTPService,
  type IAjaxResponse,
  type ServiceResponse
} from "@/common/httpService";

const localStr: string = import.meta.env.VITE_IS_LOCAL;
const isLocal: boolean = (localStr || "").toLowerCase() === "true";

let domain = import.meta.env.VITE_AUTH0_DOMAIN;
// If it's not local, add the stage to the URL
if (!isLocal) {
  domain = domain + "/api";
}

// TODO: Get this from the APIGW stage
const leadHttpService = HTTPService.getService({
  baseURL: domain,
  sendTokenByDefault: false,
  whitelist: "/"
});

class UserService {

  getUsers() {
    const response = leadHttpService
      .get<ServiceResponse<IAjaxResponse<any>>>(`/users`)
      .then(genericApiErrorHandler);

    return response;
  }
}

export default new UserService();
