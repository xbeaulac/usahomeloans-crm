import { HTTPService } from "@/common/httpService";

// export const httpService = HTTPService.getService({
//     baseURL: process.env.VUE_APP_REST_API_ENDPOINT,
//     sendTokenByDefault: false,
//     whitelist: '/'
// });

import { ref } from "vue";

// make request to fuel pricing data api which is protected by auth0
const apiBase: string = "/api";
const params = [
  "action=getPricingData",
  "company=XOJET Aviation LLC",
  "icao=KTEB",
  "vendor_id=",
  `newest_only=1`,
];
const apiServerUrl = `/fuel_pricing/?` + params.join("&");

export const apiEndpoint = ref<string>("");
export const apiResponse = ref<string>(
  "Click a button to make an API request..."
);
export const httpService = HTTPService.getService({
  baseURL: apiBase,
  sendTokenByDefault: false,
  whitelist: "/",
});

export const getProtectedResource = async (): Promise<void> => {
  apiEndpoint.value = "GET " + apiServerUrl;

  try {
    const data = await httpService.get(apiServerUrl);
    apiResponse.value = JSON.stringify(data, null, 2);
  } catch (err: any) {
    console.error(err);
    apiResponse.value = err.message;
  }
};
