package customer.api;

import customer.domain.CustomerRequirementsReservationDetail;
import customer.service.CustomerRequirementsReservationDetailService;

public class CustomerRequirementsReservationDetailController {
    public static final String ROUTE = "/api/customer/customer-requirements-reservation-detail";
    private final CustomerRequirementsReservationDetailService service;
    public CustomerRequirementsReservationDetailController(CustomerRequirementsReservationDetailService service) { this.service = service; }
    public CustomerRequirementsReservationDetail save(Long principalId, CustomerRequirementsReservationDetail request) { return service.save(principalId, request); }
}
