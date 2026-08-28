package customer.api;

import customer.domain.PetSupReqFunc002;
import customer.service.PetSupReqFunc002Service;

public class PetSupReqFunc002Controller {
    public static final String ROUTE = "/api/customer/pet-sup-req-func002";
    private final PetSupReqFunc002Service service;
    public PetSupReqFunc002Controller(PetSupReqFunc002Service service) { this.service = service; }
    public PetSupReqFunc002 save(Long principalId, PetSupReqFunc002 request) { return service.save(principalId, request); }
}
