package customer.api;

import customer.domain.PetSupReqFunc014;
import customer.service.PetSupReqFunc014Service;

public class PetSupReqFunc014Controller {
    public static final String ROUTE = "/api/customer/pet-sup-req-func014";
    private final PetSupReqFunc014Service service;
    public PetSupReqFunc014Controller(PetSupReqFunc014Service service) { this.service = service; }
    public PetSupReqFunc014 save(Long principalId, PetSupReqFunc014 request) { return service.save(principalId, request); }
}
