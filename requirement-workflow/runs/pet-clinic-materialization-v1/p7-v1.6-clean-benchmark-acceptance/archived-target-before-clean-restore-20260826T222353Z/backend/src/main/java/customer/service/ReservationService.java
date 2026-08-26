package customer.service;

import customer.domain.Reservation;
import customer.repository.ReservationRepository;
import customer.security.ReservationAuthorization;

public class ReservationService {
    private final ReservationRepository repository;
    private final ReservationAuthorization authorization;
    public ReservationService(ReservationRepository repository, ReservationAuthorization authorization) {
        this.repository = repository;
        this.authorization = authorization;
    }
    public Reservation save(Long principalId, Reservation value) {
        authorization.assertCanWrite(principalId, value);
        return repository.save(value);
    }
}
