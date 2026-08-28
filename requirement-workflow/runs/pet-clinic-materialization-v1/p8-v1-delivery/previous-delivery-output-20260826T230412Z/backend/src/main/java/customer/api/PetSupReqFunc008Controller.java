package customer.api;

import customer.domain.PetSupReqFunc008;
import customer.service.PetSupReqFunc008Service;

public class PetSupReqFunc008Controller {
    public static final String ROUTE = "/api/customer/pet-sup-req-func008";
    private final PetSupReqFunc008Service service;
    public PetSupReqFunc008Controller(PetSupReqFunc008Service service) { this.service = service; }
    public PetSupReqFunc008 save(Long principalId, PetSupReqFunc008 request) { return service.save(principalId, request); }
}
