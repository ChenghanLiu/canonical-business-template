package customer.repository;

import customer.domain.PetSupReqFunc010;
import java.util.List;
import java.util.Optional;

public interface PetSupReqFunc010Repository {
    Optional<PetSupReqFunc010> findById(Long id);
    List<PetSupReqFunc010> findVisibleToPrincipal(Long principalId, String scope);
    PetSupReqFunc010 save(PetSupReqFunc010 value);
}
