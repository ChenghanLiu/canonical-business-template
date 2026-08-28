package customer.api;

import customer.domain.Reservation;
import customer.service.ReservationService;

public class ReservationController {
    public static final String ROUTE = "/api/customer/reservation";
    private final ReservationService service;
    public ReservationController(ReservationService service) { this.service = service; }
    public Reservation save(Long principalId, Reservation request) { return service.save(principalId, request); }
}
