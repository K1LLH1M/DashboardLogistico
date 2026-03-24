let ultimoData = {};
const safe = (v, def = 0) =>
  v === null || v === undefined || Number.isNaN(v) ? def : v;

const charts = {};

// === CONFIGURAÇÃO DOS GRÁFICOS ===

// 1. Pedidos bipados por Hora
charts.bipadosHoraChart = new Chart(
  document.getElementById("bipadosHoraChart"),
  {
    type: "bar", // Alterado de 'line' para 'bar'
    data: {
      labels: [],
      datasets: [
        {
          label: "Pedidos Bipados por Hora",
          data: [],
          backgroundColor: "#0FC2C0", // Cor das barras
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false, // Adicionado para melhor ajuste no container
      plugins: {
        legend: { display: false }, // Oculta a legenda para um visual mais limpo
        datalabels: {
          anchor: "end", // Posiciona o rótulo no topo da barra
          align: "end", // Alinha o texto no topo
          color: "#ffffff",
          font: { weight: "bold" },
          formatter: (value) => (value > 0 ? value : ""), // Oculta o rótulo se o valor for 0
        },
      },
      scales: {
        x: {
          ticks: { color: "#ffffff" },
          grid: { color: "rgba(255, 255, 255, 0.1)" },
        },
        y: {
          beginAtZero: true,
          ticks: { color: "#ffffff" },
          grid: { color: "rgba(255, 255, 255, 0.1)" },
          grace: "20%", // <-- ADICIONE ESTA LINHA
        },
      },
    },
    plugins: [ChartDataLabels],
  },
);

// 2. Pedidos bipados Hora-homem
charts.bipadosHhChart = new Chart(document.getElementById("bipadosHhChart"), {
  type: "bar",
  data: {
    labels: [],
    datasets: [
      { label: "Pedidos Bipados HH", data: [], backgroundColor: "#0FC2C0" },
    ],
  },
  options: {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      datalabels: {
        anchor: "end", // <-- ALTERADO
        align: "end", // <-- ALTERADO
        color: "#fff",
        font: { weight: "bold" },
        formatter: (value) => Math.round(value),
      },
    },
    scales: {
      x: {
        beginAtZero: true,
        ticks: { color: "#ffffff" },
        grid: { color: "rgba(255, 255, 255, 0.1)" },
      },
      y: {
        ticks: { color: "#ffffff" },
        grid: { color: "rgba(255, 255, 255, 0.1)" },
        grace: "20%", // <-- ADICIONE ESTA LINHA
      },
    },
  },
  plugins: [ChartDataLabels],
});

// 3. Pedidos Faturados por Dia
charts.pedidosDiaChart = new Chart(document.getElementById("pedidosDiaChart"), {
  type: "line", // Alterado de 'bar' para 'line'
  data: {
    labels: [],
    datasets: [
      {
        label: "Pedidos Faturados",
        data: [],
        fill: true, // Preenche a área sob a linha
        backgroundColor: "rgba(15, 194, 192, 0.2)", // Cor do preenchimento com transparência
        borderColor: "#0FC2C0", // Cor da linha
        pointBackgroundColor: "#0FC2C0", // Cor dos pontos
        pointRadius: 5, // Tamanho dos pontos
        pointHoverRadius: 7, // Tamanho dos pontos ao passar o mouse
        tension: 0.1, // Deixa a linha um pouco curvada
      },
    ],
  },
  options: {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false }, // Oculta a legenda para um visual mais limpo
      datalabels: {
        anchor: "end", // Posiciona o rótulo no final do ponto
        align: "end", // Alinha o texto no final
        color: "#ffffff",
        font: { weight: "bold" },
        offset: 8, // Distância do rótulo em relação ao ponto
        formatter: (value) => value,
      },
    },
    scales: {
      x: {
        ticks: { color: "#ffffff" },
        grid: { color: "rgba(255, 255, 255, 0.1)" },
      },
      y: {
        beginAtZero: true,
        ticks: { color: "#ffffff" },
        grid: { color: "rgba(255, 255, 255, 0.1)" },
      },
    },
  },
  plugins: [ChartDataLabels],
});

// 4. Quantidade de Entregas por Mês (CORRIGIDO: cria só uma vez)
charts.entregasMesChart = new Chart(
  document.getElementById("entregasMesChart"),
  {
    type: "bar",
    data: {
      labels: [],
      datasets: [
        {
          label: "Entregas (Pedidos Faturados)",
          data: [],
          backgroundColor: "#0FC2C0",
        },
      ],
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false },
        title: { display: false },
        datalabels: {
          anchor: "end", // <-- ADICIONADO
          align: "end", // <-- ADICIONADO
          color: "#fff",
          font: { weight: "bold" },
        },
      },
      scales: {
        x: {
          ticks: { color: "#ffffff" },
          grid: { color: "rgba(255,255,255,0.2)" },
        },
        y: {
          beginAtZero: true,
          ticks: { color: "#ffffff" },
          grid: { color: "rgba(255,255,255,0.2)" },
          grace: "20%", // <-- ADICIONE ESTA LINHA
        },
      },
    },
    plugins: [ChartDataLabels],
  },
);

// 5. Entregas em Cidades por Mês
charts.entregasOmniPorMesChart = new Chart(
  document.getElementById("entregasOmniPorMesChart"),
  {
    type: "bar",
    data: {
      labels: [],
      datasets: [
        {
          label: "Entregas por Cidade",
          data: [],
          backgroundColor: "#16d8a1ff",
        },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false }, // Oculta a legenda para um visual mais limpo
        datalabels: {
          anchor: "center",
          align: "center",
          color: "#ffffff", // Corrigido de '#ffff' para o padrão '#ffffff'
          font: { weight: "bold" },
          formatter: (value) => value,
        },
      },
      scales: {
        x: {
          beginAtZero: true,
          ticks: { color: "#ffffff" }, // <-- CORREÇÃO PRINCIPAL: Adiciona cor branca aos números do eixo X
          grid: { color: "rgba(255, 255, 255, 0.1)" },
        },
        y: {
          ticks: { color: "#ffffff", font: { size: 14 } },
          grid: { color: "rgba(255, 255, 255, 0.1)" }, // Adicionado para consistência visual
        },
      },
    },
    plugins: [ChartDataLabels],
  },
);

charts.taxaOcupacaoGauge = new Chart(
  document.getElementById("taxaOcupacaoGauge"),
  {
    type: "doughnut",
    data: {
      datasets: [
        {
          data: [0, 100], // Inicia com 0% de ocupação
          backgroundColor: ["#0FC2C0", "rgba(255, 255, 255, 0.15)"],
          borderWidth: 0,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      circumference: 180, // Define o gráfico como um semi-círculo
      rotation: 270, // Rotaciona para começar na esquerda
      cutout: "75%", // Define a espessura do anel
      plugins: {
        legend: { display: false },
        tooltip: { enabled: false },
      },
    },
    plugins: [
      {
        // Plugin customizado para desenhar o texto no centro
        id: "gaugeText",
        beforeDraw(chart) {
          const { ctx, data } = chart;
          const value = data.datasets[0].data[0];
          const text = `${value.toFixed(1)}%`;

          ctx.save();
          const x = chart.getDatasetMeta(0).data[0].x;
          const y = chart.getDatasetMeta(0).data[0].y;

          ctx.font = "bold 2rem Arial";
          ctx.fillStyle = "#FFFFFF";
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";

          ctx.fillText(text, x, y);
          ctx.restore();
        },
      },
    ],
  },
);

// === FUNÇÃO PARA ATUALIZAR O GRÁFICO DE ENTREGAS POR MÊS ===
async function updateEntregasMesChart() {
  try {
    const response = await fetch("/api/entregas_por_mes");
    const data = await response.json();
    // Corrige os labels para português
    const mesesPt = [
      "Jan",
      "Fev",
      "Mar",
      "Abr",
      "Mai",
      "Jun",
      "Jul",
      "Ago",
      "Set",
      "Out",
      "Nov",
      "Dez",
    ];
    const labelsPt = (data.labels || []).map((label) => {
      // label esperado: "Jan/2024" ou "Feb/2024"
      let [mesAbrev, ano] = label.split("/");
      let idx = [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
      ].indexOf(mesAbrev);
      return idx >= 0 ? `${mesesPt[idx]}/${ano}` : label;
    });
    charts.entregasMesChart.data.labels = labelsPt;
    charts.entregasMesChart.data.datasets[0].data = data.valores || [];
    charts.entregasMesChart.update();
  } catch (e) {
    console.error("Erro ao atualizar gráfico de entregas por mês:", e);
    charts.entregasMesChart.data.labels = [];
    charts.entregasMesChart.data.datasets[0].data = [];
    charts.entregasMesChart.update();
  }
}

// === FUNÇÃO PRINCIPAL PARA BUSCAR E ATUALIZAR ===
async function fetchAndUpdateData(periodo = null, year = null, month = null) {
  try {
    let url = "/dados";
    const params = new URLSearchParams();

    if (periodo && periodo !== "ano_mes") {
      params.append("periodo", periodo);
    } else if (year) {
      params.append("ano", year);
      if (month) params.append("mes", month);
    } else if (!periodo && !year) {
      params.append("periodo", "30");
    }

    if (params.toString()) url += "?" + params.toString();

    const r = await fetch(url);
    const data = await r.json();
    ultimoData = data;

    // === Indicadores de topo ===
    document.getElementById("pedidosFaturadosDia").innerText = safe(
      data.pedidos_faturados_dia,
      0,
    );
    document.getElementById("itensBipados").innerText = safe(
      data.itens_bipados,
      0,
    );
    document.getElementById("divergenciaSeparacao").innerText = safe(
      data.divergencia_separacao,
      0,
    );

    try {
      let percentual = safe(data.percentual_faturamento, 0);

      let textoPercentual = document.getElementById("faturamentoPercentual");
      let barraProgresso = document.getElementById("faturamentoProgressBar");

      if (textoPercentual && barraProgresso) {
        textoPercentual.innerText = percentual + "%";
        barraProgresso.style.width = percentual + "%";
      }
    } catch (e) {
      console.error("Erro ao atualizar faturamento:", e);
    }

    // === Gráficos ===
    charts.bipadosHoraChart.data.labels = data.rotulos_grafico || [];
    charts.bipadosHoraChart.data.datasets[0].data =
      data.pedidos_bipados_hora_array || [];
    charts.bipadosHoraChart.update();

    charts.bipadosHhChart.data.labels = data.rotulos_grafico || [];
    charts.bipadosHhChart.data.datasets[0].data =
      data.pedidos_bipados_hora_homem || [];
    charts.bipadosHhChart.update();

    charts.pedidosDiaChart.data.labels = data.rotulos_grafico || [];
    charts.pedidosDiaChart.data.datasets[0].data =
      data.pedidos_faturados_dia_array || [];
    charts.pedidosDiaChart.update();

    // Atualiza o gráfico de entregas por mês (chama função separada)
    await updateEntregasMesChart();

    // Entregas em cidades por mês
    const labelsCidades = (data.cidades_por_dia || []).map(
      (item) => item.cidade,
    );
    const dataCidades = (data.cidades_por_dia || []).map((item) => item.valor);
    charts.entregasOmniPorMesChart.data.labels = labelsCidades;
    charts.entregasOmniPorMesChart.data.datasets[0].data = dataCidades;
    charts.entregasOmniPorMesChart.update();

    // === Atualiza o footer de divergências por separador ===
    const footerSeparadores = document.getElementById("footerSeparadores");
    footerSeparadores.innerHTML = "";
    const ranking = (data.divergencias_ranking || []).slice(0, 6);
    if (ranking.length === 0) {
      footerSeparadores.innerHTML =
        "<span>Nenhuma divergência registrada no período.</span>";
    } else {
      ranking.forEach((item) => {
        const div = document.createElement("div");
        div.className = "footer-separador";
        div.innerHTML = `${item.nome}: ${item.valor}`;
        footerSeparadores.appendChild(div);
      });
    }

    // === Última atualização ===
    document.getElementById("updateDate").innerText =
      data.ultima_atualizacao || "--/--/----";
  } catch (e) {
    console.error("Erro ao buscar dados:", e);
  }
}

// === FUNÇÕES DE FILTRO (Corrigidas para Assincronicidade) ===

async function setupFilters() {
  const periodoSelect = document.getElementById("periodoFilter");
  const yearSelect = document.getElementById("yearFilter");
  const monthSelect = document.getElementById("monthFilter");

  let savedPeriodo = localStorage.getItem("periodoFilter") || "30";
  const savedYear = localStorage.getItem("yearFilter");
  const savedMonth = localStorage.getItem("monthFilter");

  periodoSelect.value = savedPeriodo;

  const toggleYearMonthFilters = (habilitar) => {
    yearSelect.disabled = !habilitar;
    monthSelect.disabled = !habilitar;
  };

  await populateYearList(yearSelect);

  if (savedYear) yearSelect.value = savedYear;
  const usarAnoMes = savedPeriodo === "ano_mes";
  toggleYearMonthFilters(usarAnoMes);

  if (usarAnoMes && savedYear) {
    await populateMonthFilter(savedYear, monthSelect, savedMonth);
  }

  periodoSelect.addEventListener("change", (event) => {
    const periodoSelecionado = event.target.value;
    localStorage.setItem("periodoFilter", periodoSelecionado);
    const usarAnoMesNovo = periodoSelecionado === "ano_mes";
    toggleYearMonthFilters(usarAnoMesNovo);

    if (usarAnoMesNovo) {
      // limpa armazenamento e selects
      localStorage.setItem("yearFilter", "");
      localStorage.setItem("monthFilter", "");
      yearSelect.value = "";
      monthSelect.innerHTML = '<option value="">Selecione o Mês</option>';
      toggleYearMonthFilters(true);
      // NÃO chamar fetch aqui
      return;
    }

    // Se sair do modo ano_mes, resetar e buscar pelo período padrão
    localStorage.setItem("yearFilter", "");
    localStorage.setItem("monthFilter", "");
    yearSelect.value = "";
    monthSelect.value = "";
    toggleYearMonthFilters(false);
    fetchAndUpdateData(periodoSelecionado);
  });

  yearSelect.addEventListener("change", async (event) => {
    const anoSelecionado = event.target.value;
    localStorage.setItem("yearFilter", anoSelecionado);
    localStorage.setItem("monthFilter", ""); // Reseta o mês

    // Se não houver ano selecionado, limpa o select de meses e não busca
    if (!anoSelecionado) {
      monthSelect.innerHTML = '<option value="">Selecione o Mês</option>';
      return;
    }

    // Popula meses e força placeholder "Selecione o Mês" (sem selecionar automaticamente)
    await populateMonthFilter(anoSelecionado, monthSelect);
    monthSelect.value = ""; // garante que nenhum mês esteja selecionado
    // NÃO chamar fetch aqui — só quando o usuário escolher o mês
  });

  monthSelect.addEventListener("change", (event) => {
    const mesSelecionado = event.target.value;
    if (!mesSelecionado) return; // Se não houver mês, não atualiza

    localStorage.setItem("monthFilter", mesSelecionado);
    // Só agora chamamos o fetch com ano + mês
    fetchAndUpdateData(null, yearSelect.value, mesSelecionado);
  });

  // Inicialização: se estava em ano_mes mas não tinha mês salvo, não buscar nada
  if (usarAnoMes && savedYear) {
    if (savedMonth) {
      fetchAndUpdateData(null, savedYear, savedMonth);
    }
    // caso contrário, aguarda seleção do mês
  } else {
    fetchAndUpdateData(savedPeriodo);
  }
}

async function populateYearList(select) {
  try {
    const response = await fetch("/anos");
    const anos = await response.json();
    select.innerHTML = '<option value="">Selecione o Ano</option>';
    anos.forEach((ano) => {
      const option = document.createElement("option");
      option.value = ano;
      option.innerText = ano;
      select.appendChild(option);
    });
  } catch (error) {
    console.error("Erro ao carregar a lista de anos:", error);
  }
}

async function populateMonthFilter(ano, select, savedMonth = null) {
  const nomesMeses = [
    "Janeiro",
    "Fevereiro",
    "Março",
    "Abril",
    "Maio",
    "Junho",
    "Julho",
    "Agosto",
    "Setembro",
    "Outubro",
    "Novembro",
    "Dezembro",
  ];

  // Coloca um placeholder que obriga o usuário a escolher um mês
  select.innerHTML = '<option value="">Selecione o Mês</option>';
  if (!ano) return;

  try {
    const response = await fetch(`/meses?ano=${ano}`);
    const meses = await response.json();
    meses.forEach((mesNumero) => {
      const nomeMes = nomesMeses[mesNumero - 1];
      const option = document.createElement("option");
      option.value = mesNumero;
      option.innerText = nomeMes;
      select.appendChild(option);
    });
    if (savedMonth) select.value = savedMonth;
  } catch (error) {
    console.error("Erro ao carregar a lista de meses:", error);
  }
}

// === INICIALIZAÇÃO ===
document.addEventListener("DOMContentLoaded", () => {
  setupFilters();

  // ADICIONE ESTE BLOCO DE CÓDIGO AQUI
  // Adiciona a funcionalidade de recarregar a página ao botão de atualização
  const reloadButton = document.getElementById("reloadButton");
  if (reloadButton) {
    reloadButton.addEventListener("click", function () {
      const icon = reloadButton.querySelector("i");

      // Adiciona um feedback visual para o usuário
      icon.classList.add("fa-spin"); // Adiciona a animação de giro
      reloadButton.style.cursor = "progress"; // Muda o cursor para indicar carregamento

      // Recarrega a página forçando a busca do servidor (ignora o cache)
      location.reload(true);
    });
  }
});
