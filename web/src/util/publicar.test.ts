// (2/12, pedido de Julián) Hashtags aparte del copy: textoPlano no se come el # de un renglón que empieza con un hashtag ni rompe
// «#frase_del_dia», y conHashtags los pone al final del caption solo en Instagram y Facebook, sin repetirlos si ya estaban.
import { describe, expect, it } from "vitest";
import { conHashtags, hashtagsNormales, textoPlano } from "./publicar";

describe("textoPlano", () => {
  it("saca títulos markdown (con espacio después del #) pero deja los hashtags", () => {
    expect(textoPlano("# Título\n\nHola")).toBe("Título\n\nHola");
    expect(textoPlano("Hola\n\n#Gratitud #VivirAgradecidos")).toBe("Hola\n\n#Gratitud #VivirAgradecidos");
    expect(textoPlano("#Gratitud _hoy_ #frase_del_dia #_raro_")).toBe("#Gratitud hoy #frase_del_dia #_raro_");
  });

  it("sigue sacando negritas y links", () => {
    expect(textoPlano("**Gratitud** es la [llave](https://x.y).")).toBe("Gratitud es la llave.");
  });
});

describe("conHashtags", () => {
  it("normaliza y los suma al final solo en Instagram y Facebook", () => {
    expect(hashtagsNormales(" gratitud, #Vivir ##vivir ")).toEqual(["#gratitud", "#Vivir"]);
    expect(conHashtags("Hola.", "gratitud #Vivir", "instagram")).toBe("Hola.\n\n#gratitud #Vivir");
    expect(conHashtags("Hola.", "#Gratitud", "facebook")).toBe("Hola.\n\n#Gratitud");
    expect(conHashtags("Hola.", "#Gratitud", "wordpress")).toBe("Hola.");
    expect(conHashtags("Hola.", "#Gratitud", "youtube")).toBe("Hola.");
    expect(conHashtags("Hola.", "", "instagram")).toBe("Hola.");
    expect(conHashtags("", "#Gratitud", "instagram")).toBe("#Gratitud");
  });

  it("no los repite si el texto ya termina con los mismos", () => {
    expect(conHashtags("Hola.\n\n#Gratitud #Vivir", "#Gratitud #Vivir", "instagram")).toBe("Hola.\n\n#Gratitud #Vivir");
    expect(conHashtags("Hola. #gratitud #vivir", "#Gratitud #Vivir", "instagram")).toBe("Hola. #gratitud #vivir");
    expect(conHashtags("Fundación Vivir Agradecidos", "#Vivir #Agradecidos", "instagram")).toBe("Fundación Vivir Agradecidos\n\n#Vivir #Agradecidos");
  });
});
