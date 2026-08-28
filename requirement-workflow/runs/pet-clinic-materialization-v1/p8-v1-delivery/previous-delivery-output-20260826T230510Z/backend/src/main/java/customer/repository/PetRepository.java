package customer.repository;

import customer.domain.Pet;
import java.util.List;
import java.util.Optional;

public interface PetRepository {
    Optional<Pet> findById(Long id);
    List<Pet> findVisibleToPrincipal(Long principalId, String scope);
    Pet save(Pet value);
}
