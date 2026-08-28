package customer.api;

import customer.domain.PetSupReqFunc010;
import customer.service.PetSupReqFunc010Service;

public class PetSupReqFunc010Controller {
    public static final String ROUTE = "/api/customer/pet-sup-req-func010";
    private final PetSupReqFunc010Service service;
    public PetSupReqFunc010Controller(PetSupReqFunc010Service service) { this.service = service; }
    public PetSupReqFunc010 save(Long principalId, PetSupReqFunc010 request) { return service.save(principalId, request); }
}
