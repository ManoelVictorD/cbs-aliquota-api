import http from "k6/http";
import { check } from "k6";

export const options = {
  vus: 10,
  duration: "30s",
  thresholds: { http_req_duration: ["p(95)<300"], http_req_failed: ["rate<0.01"] },
};

const corpo = JSON.stringify({
  regime: "lucro_presumido",
  documento: "nfe_55",
  operacao: "padrao",
  data_emissao: "2027-01-15",
  valor_base: 1000,
});

export default function () {
  const resposta = http.post("http://127.0.0.1:8000/v1/alíquota", corpo, {
    headers: { "Content-Type": "application/json" },
  });
  check(resposta, { "status 200": (r) => r.status === 200 });
}
